"""redact_snapshot 的完整测试：覆盖标量、字典、列表、深度、条目、长度、敏感键、自引用等分支。"""

import pytest

from app.agents.harness import (
    MAX_SNAPSHOT_DEPTH,
    MAX_SNAPSHOT_ITEMS,
    MAX_SNAPSHOT_STRING_LENGTH,
    redact_snapshot,
)


# ============================================================
# 1. 标量分支：原样保留
# ============================================================
class TestScalars:
    @pytest.mark.parametrize("value", [0, 1, -5, 3.14, True, False, None, ""])
    def test_scalars_returned_as_is(self, value):
        assert redact_snapshot(value) == value

    def test_short_string_kept(self):
        s = "hello world"
        assert redact_snapshot(s) == s

    def test_string_at_exact_limit_not_truncated(self):
        s = "a" * MAX_SNAPSHOT_STRING_LENGTH
        assert redact_snapshot(s) == s
        assert "[truncated]" not in redact_snapshot(s)

    def test_string_over_limit_truncated(self):
        s = "a" * (MAX_SNAPSHOT_STRING_LENGTH + 50)
        out = redact_snapshot(s)
        assert out.endswith("...[truncated]")
        assert len(out) == MAX_SNAPSHOT_STRING_LENGTH + len("...[truncated]")
        assert out.startswith("a" * MAX_SNAPSHOT_STRING_LENGTH)


# ============================================================
# 2. 敏感键：字段名命中正则或 key 为 token → [redacted]
# ============================================================
class TestSensitiveKeys:
    @pytest.mark.parametrize(
        "key",
        [
            "api_key", "apiKey", "api-key", "API_KEY",
            "authorization", "Authorization",
            "password", "PASSWORD",
            "secret", "client_secret",
            "cookie", "credential",
            "access_token", "refresh_token", "auth_token",
            "bearer_token", "api_token",
            "token", "TOKEN",
        ],
    )
    def test_sensitive_key_value_redacted(self, key):
        out = redact_snapshot({key: "super-secret-value"})
        assert out[key] == "[redacted]"

    def test_non_sensitive_key_kept(self):
        out = redact_snapshot({"username": "alice", "message": "hi"})
        assert out == {"username": "alice", "message": "hi"}

    def test_nested_secret_redacted(self):
        # 文档里的示例
        result = redact_snapshot({"api_key": "test-key", "nested": {"password": "test-password"}})
        assert result["api_key"] == "[redacted]"
        assert result["nested"]["password"] == "[redacted]"

    def test_secret_in_list_of_dicts_redacted(self):
        out = redact_snapshot([{"api_key": "k1"}, {"password": "p1"}, {"ok": 1}])
        assert out[0]["api_key"] == "[redacted]"
        assert out[1]["password"] == "[redacted]"
        assert out[2] == {"ok": 1}

    def test_secret_inside_value_not_redacted(self):
        """匹配的是键名而不是值：藏在值里的密钥不会被脱敏（文档 6.6 的已知限制）。"""
        out = redact_snapshot({"message": "call failed, api_key=sk-xxx"})
        assert out["message"] == "call failed, api_key=sk-xxx"


# ============================================================
# 3. 字典分支：条目上限
# ============================================================
class TestDict:
    def test_dict_below_limit_kept_fully(self):
        d = {f"k{i}": i for i in range(MAX_SNAPSHOT_ITEMS)}
        out = redact_snapshot(d)
        assert len(out) == MAX_SNAPSHOT_ITEMS
        assert "[truncated-items]" not in out

    def test_dict_over_limit_truncated_with_count(self):
        total = MAX_SNAPSHOT_ITEMS + 30
        d = {f"k{i}": i for i in range(total)}
        out = redact_snapshot(d)
        print(out)
        # 保留前 200 个 + 一个 [truncated-items] 键
        assert len(out) == MAX_SNAPSHOT_ITEMS + 1
        assert out["[truncated-items]"] == total - MAX_SNAPSHOT_ITEMS

    def test_empty_dict(self):
        assert redact_snapshot({}) == {}

    def test_dict_key_truncated_to_200_chars(self):
        long_key = "k" * 500
        out = redact_snapshot({long_key: 1})
        keys = list(out.keys())
        assert len(keys[0]) == 200


# ============================================================
# 4. 列表分支：条目上限 + str/bytes 不按序列处理
# ============================================================
class TestList:
    def test_list_below_limit_kept(self):
        lst = list(range(MAX_SNAPSHOT_ITEMS))
        out = redact_snapshot(lst)
        assert out == lst

    def test_list_over_limit_appends_marker(self):
        total = MAX_SNAPSHOT_ITEMS + 7
        lst = list(range(total))
        out = redact_snapshot(lst)
        print(out)
        assert len(out) == MAX_SNAPSHOT_ITEMS + 1
        assert out[-1] == f"[truncated-items:{total - MAX_SNAPSHOT_ITEMS}]"
        assert out[:MAX_SNAPSHOT_ITEMS] == list(range(MAX_SNAPSHOT_ITEMS))

    def test_empty_list(self):
        assert redact_snapshot([]) == []

    def test_string_is_not_treated_as_sequence(self):
        # 字符串是 Sequence，必须走字符串分支而不是逐字符递归
        out = redact_snapshot("abc")
        assert out == "abc"

    def test_bytes_is_not_treated_as_sequence(self):
        out = redact_snapshot(b"abc")
        # bytes 不属于标量分支，落到"其他分支"→ str()
        assert out == "b'abc'"

    def test_tuple_is_treated_as_sequence(self):
        out = redact_snapshot((1, "a", {"password": "x"}))
        assert out == [1, "a", {"password": "[redacted]"}]


# ============================================================
# 5. 深度闸：超过 MAX_SNAPSHOT_DEPTH 返回占位符
# ============================================================
class TestDepth:
    def test_depth_below_limit_ok(self):
        # 构造 depth = MAX_SNAPSHOT_DEPTH - 1 的嵌套
        value = "leaf"
        for _ in range(MAX_SNAPSHOT_DEPTH - 1):
            value = {"n": value}
        out = redact_snapshot(value)
        assert "[truncated-depth]" not in str(out)

    def test_depth_at_limit_truncated(self):
        value = "leaf"
        for _ in range(MAX_SNAPSHOT_DEPTH):
            value = {"n": value}
        out = redact_snapshot(value)
        assert "[truncated-depth]" in str(out)

    def test_self_reference_does_not_infinite_loop(self):
        """自引用结构应被深度闸挡住，不能无限递归。"""
        d: dict = {}
        d["self"] = d
        out = redact_snapshot(d)
        assert "[truncated-depth]" in str(out)


# ============================================================
# 6. 综合 / 结构可回放
# ============================================================
class TestIntegration:
    def test_nested_structure_preserved_and_redacted(self):
        payload = {
            "user": {"name": "alice", "password": "p@ss"},
            "tokens": [{"access_token": "a1"}, {"refresh_token": "r1"}],
            "count": 3,
            "ok": True,
            "nothing": None,
        }
        out = redact_snapshot(payload)
        assert out["user"]["name"] == "alice"
        assert out["user"]["password"] == "[redacted]"
        assert out["tokens"][0]["access_token"] == "[redacted]"
        assert out["tokens"][1]["refresh_token"] == "[redacted]"
        assert out["count"] == 3
        assert out["ok"] is True
        assert out["nothing"] is None

    def test_output_is_json_serializable(self):
        import json

        payload = {
            "api_key": "x",
            "nested": {"password": "y", "list": [1, 2, {"secret": "z"}]},
        }
        out = redact_snapshot(payload)
        # 不应抛异常
        json.dumps(out)

    def test_original_not_mutated(self):
        payload = {"api_key": "k", "data": [1, 2]}
        redact_snapshot(payload)
        assert payload == {"api_key": "k", "data": [1, 2]}

    def test_non_standard_object_converted_to_str(self):
        class Foo:
            def __str__(self):
                return "foo-str"

        out = redact_snapshot(Foo())
        assert out == "foo-str"



# uv run pytest tests/test_redact_snapshot.py -q -s 
# {'k0': 0, 'k1': 1, 'k2': 2, 'k3': 3, 'k4': 4, 'k5': 5, 'k6': 6, 'k7': 7, 'k8': 8, 'k9': 9, 'k10': 10, 'k11': 11, 'k12': 12, 'k13': 13, 'k14': 14, 'k15': 15, 'k16': 16, 'k17': 17, 'k18': 18, 'k19': 19, 'k20': 20, 'k21': 21, 'k22': 22, 'k23': 23, 'k24': 24, 'k25': 25, 'k26': 26, 'k27': 27, 'k28': 28, 'k29': 29, 'k30': 30, 'k31': 31, 'k32': 32, 'k33': 33, 'k34': 34, 'k35': 35, 'k36': 36, 'k37': 37, 'k38': 38, 'k39': 39, 'k40': 40, 'k41': 41, 'k42': 42, 'k43': 43, 'k44': 44, 'k45': 45, 'k46': 46, 'k47': 47, 'k48': 48, 'k49': 49, 'k50': 50, 'k51': 51, 'k52': 52, 'k53': 53, 'k54': 54, 'k55': 55, 'k56': 56, 'k57': 57, 'k58': 58, 'k59': 59, 'k60': 60, 'k61': 61, 'k62': 62, 'k63': 63, 'k64': 64, 'k65': 65, 'k66': 66, 'k67': 67, 'k68': 68, 'k69': 69, 'k70': 70, 'k71': 71, 'k72': 72, 'k73': 73, 'k74': 74, 'k75': 75, 'k76': 76, 'k77': 77, 'k78': 78, 'k79': 79, 'k80': 80, 'k81': 81, 'k82': 82, 'k83': 83, 'k84': 84, 'k85': 85, 'k86': 86, 'k87': 87, 'k88': 88, 'k89': 89, 'k90': 90, 'k91': 91, 'k92': 92, 'k93': 93, 'k94': 94, 'k95': 95, 'k96': 96, 'k97': 97, 'k98': 98, 'k99': 99, 'k100': 100, 'k101': 101, 'k102': 102, 'k103': 103, 'k104': 104, 'k105': 105, 'k106': 106, 'k107': 107, 'k108': 108, 'k109': 109, 'k110': 110, 'k111': 111, 'k112': 112, 'k113': 113, 'k114': 114, 'k115': 115, 'k116': 116, 'k117': 117, 'k118': 118, 'k119': 119, 'k120': 120, 'k121': 121, 'k122': 122, 'k123': 123, 'k124': 124, 'k125': 125, 'k126': 126, 'k127': 127, 'k128': 128, 'k129': 129, 'k130': 130, 'k131': 131, 'k132': 132, 'k133': 133, 'k134': 134, 'k135': 135, 'k136': 136, 'k137': 137, 'k138': 138, 'k139': 139, 'k140': 140, 'k141': 141, 'k142': 142, 'k143': 143, 'k144': 144, 'k145': 145, 'k146': 146, 'k147': 147, 'k148': 148, 'k149': 149, 'k150': 150, 'k151': 151, 'k152': 152, 'k153': 153, 'k154': 154, 'k155': 155, 'k156': 156, 'k157': 157, 'k158': 158, 'k159': 159, 'k160': 160, 'k161': 161, 'k162': 162, 'k163': 163, 'k164': 164, 'k165': 165, 'k166': 166, 'k167': 167, 'k168': 168, 'k169': 169, 'k170': 170, 'k171': 171, 'k172': 172, 'k173': 173, 'k174': 174, 'k175': 175, 'k176': 176, 'k177': 177, 'k178': 178, 'k179': 179, 'k180': 180, 'k181': 181, 'k182': 182, 'k183': 183, 'k184': 184, 'k185': 185, 'k186': 186, 'k187': 187, 'k188': 188, 'k189': 189, 'k190': 190, 'k191': 191, 'k192': 192, 'k193': 193, 'k194': 194, 'k195': 195, 'k196': 196, 'k197': 197, 'k198': 198, 'k199': 199, '[truncated-items]': 30}
# [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, '[truncated-items:7]']
# 51 passed in 0.08s