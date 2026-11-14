# 对于 DBSession = Annotated[Session, Depends(get_db)] 这类"依赖类型别名"，应该定义在哪里更符合工程实践？
# 传统写法 db: Session = Depends(get_db) 中，Depends(get_db) 是参数默认值，FastAPI 通过检查默认值发现依赖。改用 Annotated 别名后，签名为 db: DBSession（即 db: Annotated[Session, Depends(get_db)]），db 没有默认值。那么：FastAPI 是如何在这种情况下发现并完成依赖注入的？

两个问题都问到了点子上，分开答。

---

## 问题一：`DBSession` 定义在哪里更好？

**结论：`deps.py`（或 `dependencies.py`）是标准做法，不要在每个 router 里重复定义，也不建议定义在"和 session 同一个类"里。**

### 为什么不重复定义

重复定义的问题很直接：

- **DRY 违背**：20 个 router 写 20 遍，改一次依赖要改 20 处。
- **类型不一致风险**：不同 router 里 `Session` 的 import 来源可能不同（`sqlalchemy.orm.Session` vs `sqlalchemy.ext.asyncio.AsyncSession`），别名 `DBSession` 名字一样但类型不同，静态检查抓不到跨文件的不一致。
- **循环导入**：router 里定义别名往往要 import `get_db`，而 `get_db` 又可能 import 模型，模型又可能 import router 相关的东西，容易绕成环。

### 为什么不定义在"session 同一个类/模块"里

如果你指的是 `app/db/session.py`（`get_db` 所在文件），**其实可以，但通常不是最优**，原因：

- `session.py` 的职责是**数据库连接管理**（engine、SessionLocal、`get_db`），把"给 FastAPI 用的依赖别名"塞进去，会让这个模块**耦合到 FastAPI 框架**。本来 `session.py` 是纯 SQLAlchemy 层，可以被脚本、CLI、测试直接复用，不需要 import fastapi。
- 更干净的分层是：`db/session.py` 只管 SQLAlchemy；`deps.py` 负责"把 DB 能力包装成 FastAPI 依赖"。

### 推荐结构

```python
# app/db/session.py  —— 纯 SQLAlchemy，不 import fastapi
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(...)
SessionLocal = sessionmaker(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

```python
# app/api/deps.py  —— FastAPI 依赖层，集中所有 Annotated 别名
from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import get_current_user
from app.models.user import User

DBSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]
# 以后 Redis、分页、租户等依赖都往这里放
```

```python
# app/api/routes/health.py
from fastapi import APIRouter
from app.api.deps import DBSession

router = APIRouter(tags=["health"])

@router.get("/health")
async def health_check(db: DBSession) -> dict[str, str]:
    ...
```

好处：
- **单一事实来源**：所有依赖别名集中一处，一眼看清应用有哪些注入能力。
- **分层清晰**：`db/` 不依赖 FastAPI，可被非 Web 代码复用；`deps.py` 是 Web 层的适配层。
- **避免循环导入**：`deps.py` 只被 router import，不反向依赖 router。
- **测试友好**：测试里 `app.dependency_overrides[get_db] = ...` 只需针对一个 `get_db`，别名自动生效。

> 如果项目很小（几个 router），把别名放在 `session.py` 里也无伤大雅；但一旦超过 5 个模块，`deps.py` 的收益就很明显了。

---



## 问题二：`db` 没有默认值，依赖是怎么注入的？

这是 `Annotated` 写法和传统 `Depends` 写法**最核心的区别**，也是很多人困惑的点。

### 关键：`Depends` 从"默认值"挪到了"类型元数据"里

**传统写法**：

```python
async def health_check(db: Session = Depends(get_db)):
```

这里 `Depends(get_db)` 是**参数默认值**。FastAPI 通过检查函数签名的默认值来发现依赖——"这个参数的默认值是个 `Depends` 对象，那我去调 `get_db()`"。

**`Annotated` 写法**：

```python
async def health_check(db: DBSession):  # 等价于 db: Annotated[Session, Depends(get_db)]
```

这里 `db` **没有默认值**，但 `Annotated[...]` 的**元数据部分**携带了 `Depends(get_db)`。FastAPI 在解析路由函数签名时，会：

1. 用 `typing.get_type_hints(func, include_extras=True)` 拿到**带 extras 的类型注解**（注意 `include_extras=True` 这个参数，否则 `Annotated` 的元数据会被剥掉）。
2. 检查注解里是否有 `Depends` 实例作为元数据。
3. 如果有 → 把它当作依赖处理，调用 `get_db()` 获得值，**作为参数传入**。

也就是说，**注入的触发条件从"默认值是 Depends"变成了"注解元数据里有 Depends"**，两者 FastAPI 都支持，只是发现路径不同。

### 那"没有默认值"会不会报错？

不会。Python 函数允许"有类型注解但无默认值"的参数，调用时由调用方传值。FastAPI 就是那个"调用方"——它在请求到达时**主动构造实参**：

```python
# 伪代码，FastAPI 内部大致做的事
kwargs = {}
for param_name, param in route_dependant.dependencies.items():
    kwargs[param_name] = await solve_dependency(param)  # 调 get_db() 等
result = await route_func(**kwargs)  # 把 db 作为实参传进去
```

所以 `db` 虽然在函数定义里"没默认值"，但**运行时一定有值**（由依赖系统提供）。如果依赖解析失败（比如 `get_db` 抛异常），请求会在进入函数前就返回错误，函数根本不会被调用。

### 为什么这种写法更好

| 维度 | `db: Session = Depends(get_db)` | `db: DBSession`（Annotated） |
|------|-------------------------------|------------------------------|
| 类型检查 | 默认值和类型混在一起，mypy 对 `db` 的推断可能受干扰 | `db` 的真实类型就是 `Session`，IDE/mypy 完全正确 |
| 可读性 | 每行都很长，`Depends(...)` 淹没了类型信息 | 签名干净，`db: DBSession` 一目了然 |
| 复用 | 每处重复写 `Depends(get_db)` | 别名复用一次 |
| FastAPI 官方 | 旧推荐 | **新推荐**（FastAPI 0.95+ 文档已转向 `Annotated`） |

### 一个容易踩的坑

如果你自己写工具函数去解析路由签名，**必须传 `include_extras=True`**，否则 `Annotated` 的 `Depends` 元数据会被 `get_type_hints` 默认剥掉，依赖就"消失"了：

```python
import typing
hints = typing.get_type_hints(func, include_extras=True)  # ✅
hints = typing.get_type_hints(func)                       # ❌ 丢失 Depends
```

这也是为什么有时候"手动复制 FastAPI 逻辑"会出诡异问题——FastAPI 内部正确用了 `include_extras=True`。

---

## 小结

1. **`DBSession` 放 `deps.py`**（FastAPI 依赖层）是标准实践；`db/session.py` 保持纯 SQLAlchemy，不耦合框架；router 里只 import 别名，绝不重复定义。
2. **`db` 没有默认值不影响注入**——`Annotated` 把 `Depends` 从"默认值位置"挪到了"类型元数据位置"，FastAPI 通过解析带 extras 的类型注解发现依赖，并在运行时**主动构造实参**传给函数。这是 FastAPI 0.95+ 推荐的写法，对静态类型检查更友好。

