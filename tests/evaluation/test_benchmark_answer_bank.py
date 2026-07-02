"""
tests/evaluation/test_benchmark_answer_bank.py
BenchmarkAnswerBank 单元测试 — topic_id + profile_id lookup。

注意：
- profiles.yaml 在运行 benchmark-generate-profiles 之前可能为空，
  依赖真实文件的测试会在文件为空时自动跳过。
- BenchmarkAnswerBank 直接读取 profile_truth_pack.yaml。
"""
from __future__ import annotations

import textwrap
from pathlib import Path

import pytest
import yaml

from miletalk.data_catalog.profiles import (
    ProfileRegistry,
    infer_tags_from_profile,
)
from miletalk.data_catalog.answer_bank import BenchmarkAnswerBank


# ============================================================
# Helpers
# ============================================================

def _make_profile(pid="p001", car="Veltrix Model E", child_name=None, child_age=None,
                  work_address="Northgate Business Park", occupation="Engineer", hometown_city="thornwick"):
    return {
        "id": pid,
        "user_profile": {
            "name": "Test User",
            "gender": "Male",
            "home_address": "12 Garrowby Boulevard, Calbridge District, Bramleigh",
            "work_address": work_address,
            "car_model": car,
            "child_name": child_name,
            "child_age": child_age,
            "hometown_city": hometown_city,
            "metadata": {"occupation": occupation},
        },
        "tags": infer_tags_from_profile({
            "name": "Test User", "gender": "Male",
            "home_address": "12 Garrowby Boulevard, Calbridge District, Bramleigh",
            "work_address": work_address,
            "car_model": car,
            "child_name": child_name, "child_age": child_age,
            "hometown_city": hometown_city,
            "metadata": {"occupation": occupation},
        }),
        "notes": "temporary test profile",
    }


# ============================================================
# ProfileRegistry（基于临时文件的纯单元测试）
# ============================================================

class TestProfileRegistryUnit:
    """不依赖真实 profiles.yaml 的单元测试，使用 tmp_path fixture。"""

    def test_loads_multiple_profiles(self, tmp_path):
        p = tmp_path / "profiles.yaml"
        profiles = [_make_profile("p001"), _make_profile("p002")]
        p.write_text(yaml.dump(profiles, allow_unicode=True), encoding="utf-8")
        reg = ProfileRegistry(path=p)
        assert len(reg) == 2

    def test_get_by_id(self, tmp_path):
        p = tmp_path / "profiles.yaml"
        p.write_text(yaml.dump([_make_profile("p001")], allow_unicode=True), encoding="utf-8")
        reg = ProfileRegistry(path=p)
        profile = reg.get("p001")
        assert profile is not None
        assert profile.id == "p001"

    def test_nonexistent_returns_none(self, tmp_path):
        p = tmp_path / "profiles.yaml"
        p.write_text(yaml.dump([_make_profile("p001")], allow_unicode=True), encoding="utf-8")
        reg = ProfileRegistry(path=p)
        assert reg.get("p999") is None

    def test_empty_file_returns_empty_registry(self, tmp_path):
        p = tmp_path / "profiles.yaml"
        p.write_text("# just a comment\n", encoding="utf-8")
        reg = ProfileRegistry(path=p)
        assert len(reg) == 0

    def test_filter_by_tag(self, tmp_path):
        p = tmp_path / "profiles.yaml"
        profiles = [
            _make_profile("p001", car="Veltrix Model E"),   # electric
            _make_profile("p002", car="Vorenza Sedan 2.0"), # fuel
        ]
        p.write_text(yaml.dump(profiles, allow_unicode=True), encoding="utf-8")
        reg = ProfileRegistry(path=p)
        electric = reg.filter_by_tag("electric")
        assert len(electric) == 1
        assert electric[0].id == "p001"

    def test_to_user_profile_dict_injects_id(self, tmp_path):
        p = tmp_path / "profiles.yaml"
        p.write_text(yaml.dump([_make_profile("p001")], allow_unicode=True), encoding="utf-8")
        reg = ProfileRegistry(path=p)
        profile = reg.get("p001")
        d = profile.to_user_profile_dict(inject_profile_id=True)
        assert d["metadata"]["benchmark_profile_id"] == "p001"

    def test_get_car_type_electric(self, tmp_path):
        p = tmp_path / "profiles.yaml"
        p.write_text(yaml.dump([_make_profile("p001", car="Veltrix Model E")], allow_unicode=True), encoding="utf-8")
        reg = ProfileRegistry(path=p)
        assert reg.get("p001").get_car_type() == "electric"

    def test_get_car_type_fuel(self, tmp_path):
        p = tmp_path / "profiles.yaml"
        p.write_text(yaml.dump([_make_profile("p002", car="Vorenza Coupe")], allow_unicode=True), encoding="utf-8")
        reg = ProfileRegistry(path=p)
        assert reg.get("p002").get_car_type() == "fuel"

    def test_get_car_type_phev(self, tmp_path):
        p = tmp_path / "profiles.yaml"
        p.write_text(yaml.dump([_make_profile("p003", car="Quintor Crossover PHEV")], allow_unicode=True), encoding="utf-8")
        reg = ProfileRegistry(path=p)
        assert reg.get("p003").get_car_type() == "phev"


# ============================================================
# infer_tags_from_profile（纯逻辑，无 IO）
# ============================================================

class TestInferTagsFromProfile:
    def test_electric_employed_parent(self):
        d = {
            "home_address": "12 Garrowby Boulevard, Calbridge District, Bramleigh",
            "work_address": "Northgate Business Park",
            "car_model": "Veltrix Model E",
            "child_name": "Alice", "child_age": 8,
            "hometown_city": "thornwick",
            "metadata": {"occupation": "Engineer"},
        }
        tags = infer_tags_from_profile(d)
        assert "employed" in tags
        assert "parent" in tags
        assert "electric" in tags
        assert "has_hometown" in tags
        assert "no_parent" not in tags

    def test_fuel_not_employed_parent(self):
        d = {
            "home_address": "7 Ellesmere Way, Pembridge District, Costermere",
            "work_address": None,
            "car_model": "Halcyne SUV 2.0",
            "child_name": "Oliver", "child_age": 4,
            "metadata": {"occupation": "Homemaker"},
        }
        tags = infer_tags_from_profile(d)
        assert "not_employed" in tags
        assert "parent" in tags
        assert "fuel" in tags

    def test_phev_employed_no_parent(self):
        d = {
            "home_address": "3 Mosswell Way, Aldermere",
            "work_address": "Aldermere Tech Campus",
            "car_model": "Quintor Crossover PHEV",
            "metadata": {"occupation": "Product Manager"},
        }
        tags = infer_tags_from_profile(d)
        assert "phev" in tags
        assert "no_parent" in tags
        assert "employed" in tags

    def test_strandive_series_is_phev_not_electric(self):
        d = {
            "home_address": "8 Quarrendon Road, Veldpost",
            "work_address": "Veldpost Harbor Office",
            "car_model": "Strandive Touring HEV",
            "metadata": {"occupation": "Civil Servant"},
        }
        tags = infer_tags_from_profile(d)
        assert "phev" in tags
        assert "electric" not in tags

    def test_no_hometown(self):
        d = {"home_address": "somewhere", "metadata": {}}
        tags = infer_tags_from_profile(d)
        assert "has_hometown" not in tags

    def test_electric_driveln(self):
        d = {"home_address": "x", "car_model": "Driveln Compact EV", "metadata": {}}
        tags = infer_tags_from_profile(d)
        assert "electric" in tags

    def test_aurorra_electric(self):
        d = {"home_address": "x", "car_model": "Aurorra Sport EV", "metadata": {}}
        tags = infer_tags_from_profile(d)
        assert "electric" in tags

    def test_veltrix_electric(self):
        d = {"home_address": "x", "car_model": "Veltrix Touring 400", "metadata": {}}
        tags = infer_tags_from_profile(d)
        assert "electric" in tags

    def test_junipeer_is_phev(self):
        d ={"home_address": "x", "car_model": "Junipeer Hybrid Wagon", "metadata": {}}
        tags = infer_tags_from_profile(d)
        assert "phev" in tags
        assert "fuel" not in tags


# ============================================================
# BenchmarkAnswerBank（依赖 profile_truth_pack.yaml）
# ============================================================

class TestBenchmarkAnswerBankUnit:
    """基于临时文件的纯单元测试。"""

    def _make_bank(self, tmp_path, truth_yaml=""):
        truth_pack = tmp_path / "profile_truth_pack.yaml"
        truth_pack.write_text(truth_yaml, encoding="utf-8")
        return BenchmarkAnswerBank(truth_pack_path=truth_pack)

    def test_preference_lookup_hit(self, tmp_path):
        truth_yaml = textwrap.dedent("""
        p001:
          preferences:
            pref_setup_coffee:
              canonical_value: "只喝冰美式"
              update_replacements: ["改喝绿茶"]
              render_hints: ["随口一说"]
        """)
        bank = self._make_bank(tmp_path, truth_yaml=truth_yaml)
        ans = bank.lookup_preference("p001", "pref_setup_coffee")
        assert ans is not None
        assert ans.canonical_value == "只喝冰美式"
        assert "改喝绿茶" in ans.update_replacements

    def test_preference_lookup_miss(self, tmp_path):
        bank = self._make_bank(tmp_path)
        assert bank.lookup_preference("p001", "pref_setup_coffee") is None

    def test_procedural_lookup_hit(self, tmp_path):
        truth_yaml = textwrap.dedent("""
        p001:
          procedurals:
            proc_setup_morning:
              canonical_steps:
                - "调空调到22度"
                - "播放早间歌单"
              render_hints: ["按顺序说"]
        """)
        bank = self._make_bank(tmp_path, truth_yaml=truth_yaml)
        ans = bank.lookup_procedural("p001", "proc_setup_morning")
        assert ans is not None
        assert len(ans.canonical_steps) == 2
        assert "调空调到22度" in ans.canonical_steps

    def test_schedule_answer_replace(self, tmp_path):
        truth_yaml = textwrap.dedent("""
        p001:
          schedules:
            airport_pickup_person:
              mode: replace
              canonical_slots:
                person_to_pick_up: "我妈"
                flight_number: "MU5101"
        """)
        bank = self._make_bank(tmp_path, truth_yaml=truth_yaml)
        answer = bank.lookup_schedule_answer("p001", "airport_pickup_person")
        assert answer is not None
        assert answer.mode == "replace"
        assert answer.canonical_slots["person_to_pick_up"] == "我妈"
        assert not hasattr(answer, "render_hints")

    def test_schedule_answer_miss(self, tmp_path):
        bank = self._make_bank(tmp_path)
        assert bank.lookup_schedule_answer("p001", "missing_topic") is None

    def test_has_methods(self, tmp_path):
        truth_yaml = "p001:\n  preferences:\n    pref_setup_coffee:\n      canonical_value: x\n"
        bank = self._make_bank(tmp_path, truth_yaml=truth_yaml)
        assert bank.has_preference("p001", "pref_setup_coffee")
        assert not bank.has_preference("p001", "missing")

    def test_list_topics(self, tmp_path):
        truth_yaml = textwrap.dedent("""
        p001:
          preferences:
            pref_setup_coffee:
              canonical_value: x
          procedurals:
            proc_setup_morning:
              canonical_steps: [a]
        """)
        bank = self._make_bank(tmp_path, truth_yaml=truth_yaml)
        assert "pref_setup_coffee" in bank.list_preference_topics()
        assert "proc_setup_morning" in bank.list_procedural_topics()


# ============================================================
# 依赖真实文件的集成测试（profiles.yaml 有内容时才运行）
# ============================================================

def _real_profiles_available():
    """检查 data/benchmark/profiles.yaml 是否有有效 profile。"""
    try:
        reg = ProfileRegistry()
        return len(reg) > 0
    except Exception:
        return False


@pytest.mark.skipif(not _real_profiles_available(), reason="profiles.yaml 为空，需先运行 benchmark-generate-profiles")
class TestProfileRegistryIntegration:
    def test_has_profiles(self):
        reg = ProfileRegistry()
        assert len(reg) > 0

    def test_all_profiles_have_tags(self):
        reg = ProfileRegistry()
        for p in reg.get_all():
            assert len(p.tags) > 0, f"profile {p.id} 没有 tags"

    def test_all_profiles_have_stable_id(self):
        reg = ProfileRegistry()
        for p in reg.get_all():
            assert p.id and p.id.startswith("p"), f"profile id 格式异常: {p.id}"

    def test_car_type_consistency(self):
        """每个 profile 的 car_type tag 与 get_car_type() 应一致。"""
        reg = ProfileRegistry()
        for p in reg.get_all():
            car_type = p.get_car_type()
            if car_type == "electric":
                assert "electric" in p.tags
            elif car_type == "phev":
                assert "phev" in p.tags
            elif car_type == "fuel":
                assert "fuel" in p.tags

    def test_parent_profiles_have_child_info(self):
        reg = ProfileRegistry()
        for p in reg.get_all():
            if "parent" in p.tags:
                assert p.user_profile.child_name or p.user_profile.child_age, \
                    f"profile {p.id} 有 parent tag 但无孩子信息"

    def test_preference_answer_bank_topics_profiles_and_requires_are_valid(self):
        from miletalk.data_catalog.registry import PREFERENCE_TOPICS

        reg = ProfileRegistry()
        bank = BenchmarkAnswerBank()
        topics_by_id = {topic.id: topic for topic in PREFERENCE_TOPICS}
        profile_ids = set(reg.profile_ids)

        for topic_id in bank.list_preference_topics():
            assert topic_id in topics_by_id, f"preference answer bank 引用了不存在的话题: {topic_id}"
            topic = topics_by_id[topic_id]
            requires = getattr(topic, "requires", None) or {}
            for profile_id in bank._pref.get(topic_id, {}):
                assert profile_id in profile_ids, f"preference answer bank 引用了不存在的 profile: {profile_id}"
                profile = reg.get(profile_id)
                car_type = profile.get_car_type()
                req_car = requires.get("car_type")
                if req_car == "electric":
                    assert car_type == "electric", (
                        f"topic {topic_id} requires electric, but profile {profile_id} is {car_type}"
                    )
                elif req_car == "fuel":
                    assert car_type in ("fuel", "phev"), (
                        f"topic {topic_id} requires fuel/phev, but profile {profile_id} is {car_type}"
                    )

    def test_profile_truth_pack_covers_all_applicable_preference_topics(self):
        from miletalk.data_catalog.registry import PREFERENCE_TOPICS

        reg = ProfileRegistry()
        bank = BenchmarkAnswerBank()

        for profile in reg.get_all():
            car_type = profile.get_car_type()
            for topic in PREFERENCE_TOPICS:
                requires = getattr(topic, "requires", None) or {}
                req_car = requires.get("car_type")
                if req_car == "electric" and car_type != "electric":
                    continue
                if req_car == "fuel" and car_type not in {"fuel", "phev"}:
                    continue
                assert bank.has_preference(profile.id, topic.id), (
                    f"profile_truth_pack missing preference answer: {profile.id}/{topic.id}"
                )

    def test_procedural_answer_bank_topics_profiles_and_parent_only_rules_are_valid(self):
        from miletalk.data_catalog.registry import PROCEDURAL_TOPICS

        reg = ProfileRegistry()
        bank = BenchmarkAnswerBank()
        valid_topic_ids = {topic.id for topic in PROCEDURAL_TOPICS}
        profile_ids = set(reg.profile_ids)

        for topic_id in bank.list_procedural_topics():
            assert topic_id in valid_topic_ids, f"procedural answer bank 引用了不存在的话题: {topic_id}"
            for profile_id in bank._proc.get(topic_id, {}):
                assert profile_id in profile_ids, f"procedural answer bank 引用了不存在的 profile: {profile_id}"
                profile = reg.get(profile_id)
                if topic_id == "proc_setup_school_pickup":
                    assert "parent" in profile.tags, (
                        f"topic {topic_id} 只应绑定 parent profile，但拿到了 {profile_id}"
                    )

    def test_profile_truth_pack_covers_all_applicable_procedural_topics(self):
        from miletalk.data_catalog.registry import PROCEDURAL_TOPICS

        reg = ProfileRegistry()
        bank = BenchmarkAnswerBank()

        for profile in reg.get_all():
            for topic in PROCEDURAL_TOPICS:
                if topic.id == "proc_setup_school_pickup" and "parent" not in profile.tags:
                    continue
                assert bank.has_procedural(profile.id, topic.id), (
                    f"profile_truth_pack missing procedural answer: {profile.id}/{topic.id}"
                )

    def test_profile_truth_pack_covers_schedule_pool_for_all_profiles(self):
        reg = ProfileRegistry()
        bank = BenchmarkAnswerBank()
        pool = yaml.safe_load(Path("data/schedule_pool.yaml").read_text(encoding="utf-8"))

        assert set(bank.list_schedule_topics()) == set(pool)
        for topic_id in pool:
            for profile_id in reg.profile_ids:
                assert bank.lookup_schedule_answer(profile_id, topic_id) is not None, (
                    f"profile_truth_pack missing schedule answer: {profile_id}/{topic_id}"
                )
