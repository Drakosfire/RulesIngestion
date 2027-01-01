"""Public checks need no private source or Rust installation."""

from collections import Counter
import csv
from hashlib import sha256
import io
import json
import unittest
from evals.semantic_lifting.srd_effects.composition.reconcile import catalog as c


class Catalog(unittest.TestCase):
    def test_mastery_domains_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.pre_mastery_domains).encode()).hexdigest(),
                         "819076f6ee31079e321d1bd484783c3a430ba7a99b34185e88e794d270197568")
        self.assertEqual(len(self.mastery_domains), 62)

    def test_equipment_training_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.pre_equipment_training).encode()).hexdigest(),
                         "81fd770a1ab1cb0288e91f75a16509e71f6b9c487d975957850ae1f637bb0b91")
        self.assertEqual(len(self.equipment_training), 93)

    def test_window_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.pre_windows).encode()).hexdigest(),
                         "f63b2dc6686acb2382422a12319e4e6e8ad0ec610d09dcdc35c873dcce17bae6")
        self.assertEqual(len(self.windows), 6)

    def test_alternative_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.pre_alternatives).encode()).hexdigest(),
                         "f6ad7596a085de043eabdf1a3e119f844070a71a9214f1b343ba5812e0a2d66a")
        self.assertEqual(len(self.alternatives), 16)

    def test_observation_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.pre_observations).encode()).hexdigest(),
                         "4bf625cf5d57b48935116acdf3533079f42c995aa1e8e2848d141d390b5e62ed")
        self.assertEqual(len(self.observations), 4)

    def test_collection_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.pre_book).encode()).hexdigest(),
                         "dcf0bd5929a5972897fa75b44729dde3fce747950647d69463d9467c1b7176ea")
        self.assertEqual(self.book, {"evoker_savant","spellbook","starting_book","wizard_book_growth"})

    def test_fixed_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.pre_fixed).encode()).hexdigest(),
                         "40ffdf40c00d029d5b32f12f509f7a148e0b1ce6c578171047b811ed60dffbb4")
        self.assertEqual(Counter(self.fixed),{"addition":45,"source evidence":17})

    def test_cantrip_change_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.rosters).encode()).hexdigest(),
                         "fd7a31ac24f1a180ba89dbe9165b1126286c2c98748195bc44df41342f0401bc")
        self.assertEqual(Counter(self.changes),{"local window":6,"eligible pool":6,"replacement clause":6})

    def test_roster_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.before_roster).encode()).hexdigest(),
                         "1e425b2b4d23e40d7de456304a0d617a0f1b10c4fc5b922caf2280eee76edd0e")
        self.assertEqual(Counter(row["related_capability"].split("ordinary roster / ")[1]
                         for row in self.rosters.values() if "ordinary roster / " in row["related_capability"]),
                         {"membership tested":339,"complete sets tested":8})

    def test_joining_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.earned).encode()).hexdigest(),
                         "a48f2274bc3b27f72c5d4f43a3bb8f2894490e1a6444a656e180249a1a0f86bc")
        self.assertEqual(Counter(row["related_capability"].split(" | earned training / ")[1]
                         for row in self.joined.values() if " | earned training / " in row["related_capability"]),
                         {"entry scope":29,"local award timing":7})

    def test_mixed_history_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.mixed).encode()).hexdigest(),
                         "00be10ffe9c5c18568851b1df743f7f59711935eb86007f746f90c7190740717")
        self.assertEqual(Counter(row["related_capability"].split(" | mixed history / ")[1]
                         for row in self.earned.values() if " | mixed history / " in row["related_capability"]),
                         {"earned entry comparison":38,"prior increase":2,"gain attribution":8})

    def test_option_worker_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.pre_option_worker).encode()).hexdigest(),
                         "a7b1c4d529b01123c69729b42538d8f4535d133f2cb3890c34b38c6300514055")
        self.assertEqual(self.option_sources, {"cleric", "cleric_divine_order", "cleric_thaumaturge",
                         "druid", "druid_primal_order", "druid_magician", "skill_arcana",
                         "skill_religion", "skill_nature"})

    def test_retained_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.pre_retained).encode()).hexdigest(),
                         "c95f4d78c7bf3d4aec102dfbcc1536f7cc5a4fc54c58a3b60a2e30774c8e99c5")
        self.assertEqual(self.retained, {"cleric_thaumaturge","druid_magician",
                         "cleric_cantrip_replace","druid_cantrip_replace"})

    def test_class_casting_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.pre_casting).encode()).hexdigest(),
                         "60b7b8f932d85b4cad8c5f02b0db6b40597875e8f0c174feacb3f010d42aeed4")
        self.assertEqual(len(self.casting),36)
        self.assertTrue({"spell_save_dc","spell_attack_modifier","level_advancement_table",
                         "wizard_ability","cleric_spell_ability","multi_spell_ability"} <= self.casting)
        self.assertEqual(c.rank_casting(self.pre_casting), c.read(c.CATALOG,"id"))

    def test_casting_worker_evidence_only(self):
        self.assertEqual(sha256(c.encode(self.pre_worker_casting).encode()).hexdigest(),
                         "92a04c5accc963e5308fe9babab6675d67323e4ed5c392ebab63dd0295029c18")
        self.assertEqual(self.worker_keys, self.casting)
        self.assertEqual(c.rank_casting_worker(self.pre_worker_casting), c.read(c.CATALOG,"id"))

    def test_class_source_counts_are_evidence_only(self):
        self.assertEqual(len(self.class_sources),45)
        self.assertEqual(sum("eligible without grant" in v for v in self.class_sources.values()),20)
        self.assertEqual(sum("grant outside eligibility" in v for v in self.class_sources.values()),23)
        self.assertIn("eligible without grant (druid 19)",self.class_sources["spell_poison_spray"])
        self.assertIn("grant outside eligibility (sorcerer 4, wizard 4)",self.class_sources["spell_fireball"])
        self.assertEqual(c.rank_casting_sources(self.pre_class_sources), c.read(c.CATALOG,"id"))

    def test_rank_membership_evidence_only(self):
        self.assertEqual(len(self.members),339)
        self.assertEqual(sum("eligible with evidence" in v for v in self.members.values()),45)
        self.assertIn("prior gaps covered 19",self.members["spell_poison_spray"])
        self.assertIn("prior gaps covered 90",self.members["spell_hold_person"])
        self.assertIn("excluded matches refused 8",self.members["spell_fireball"])
        self.assertEqual(c.rank_membership(self.pre_members),c.read(c.CATALOG,"id"))

    def test_independent_account_evidence_only(self):
        self.assertEqual(len(self.accounts),7)
        self.assertEqual(self.accounts["spell_bane"],"eligible ranks 20")
        self.assertEqual(self.accounts["spell_hold_monster"],"eligible ranks 12")
        self.assertEqual(self.accounts["warlock_pact_slots"],"capacity and recovery")
        self.assertEqual(c.rank_account_worker(self.pre_accounts),c.read(c.CATALOG,"id"))

    def test_mixed_source_evidence_only(self):
        self.assertEqual(len(self.mixed_casting),45)
        self.assertIn("outside menu allowed 40",self.mixed_casting["spell_true_seeing"])
        self.assertIn("same tier 1788",self.mixed_casting["spell_bane"])
        self.assertIn("two payers 0",self.mixed_casting["spell_fire_bolt"])
        self.assertIn("schedule held 144",self.mixed_casting["spell_lesser_restoration"])
        before = {k:dict(v) for k,v in self.pre_mixed_casting.items()}
        actual = c.rank_mixed_casting(self.pre_mixed_casting)
        self.assertEqual(actual,c.read(c.CATALOG,"id"))
        for key,row in actual.items():
            before[key]["related_capability"]=row["related_capability"]
        self.assertEqual(before,actual)

    def test_rank_payments_evidence_only(self):
        self.assertEqual(len(self.directed),30)
        self.assertIn("spell_bane",self.directed)
        self.assertNotIn("spell_fire_bolt",self.directed)
        self.assertEqual(c.rank_payments(self.pre_directed),c.read(c.CATALOG,"id"))

    def test_payment_worker_evidence_only(self):
        self.assertEqual(self.reader_routes,self.directed)
        self.assertEqual(c.rank_payment_worker(self.pre_routes),c.read(c.CATALOG,"id"))

    def test_placed_equipment_keeps_credit_unchanged(self):
        self.assertEqual(self.placed,self.compared)
        previous={k:v["status"] for k,v in self.before_placed.items()}
        result=c.rank_item_combat(self.before_placed)
        self.assertEqual(c.read(c.CATALOG,"id"),result)
        self.assertEqual(previous,{k:v["status"] for k,v in result.items()})
        with self.assertRaisesRegex(ValueError,"equipment combat baseline"):
            c.rank_item_combat(result)

    def test_equipment_readers_keep_credit_unchanged(self):
        self.assertEqual(self.compared,self.observed_totals)
        previous={k:v["status"] for k,v in self.before_comparison.items()}
        result=c.rank_item_projection(self.before_comparison)
        self.assertEqual(c.read(c.CATALOG,"id"),result)
        self.assertEqual(previous,{k:v["status"] for k,v in result.items()})
        with self.assertRaisesRegex(ValueError,"equipment projection baseline"):
            c.rank_item_projection(result)

    def test_worker_totals_preserve_status(self):
        self.assertEqual(self.observed_totals,self.bonuses.keys())
        previous={k:v["status"] for k,v in self.pre_totals.items()}
        result=c.rank_item_worker(self.pre_totals)
        self.assertEqual(c.read(c.CATALOG,"id"),result)
        self.assertEqual(previous,{k:v["status"] for k,v in result.items()})
        with self.assertRaisesRegex(ValueError,"modifier replay basis"):
            c.rank_item_worker(result)

    def test_compiled_modifiers_do_not_imply_execution(self):
        self.assertEqual(len(self.bonuses),4)
        self.assertIn("no using_shield",self.bonuses["magic_bracers_defense"])
        self.assertIn("on_person",self.bonuses["magic_stone_good_luck"])
        self.assertEqual(self.bonuses["magic_cloak_protection"],
                         self.bonuses["magic_ring_protection"])
        self.assertNotIn("magic_robe_stars",self.bonuses)
        before={k:v["status"] for k,v in self.pre_bonus.items()}
        result=c.rank_item_modifiers(self.pre_bonus)
        self.assertEqual(result,c.read(c.CATALOG,"id"))
        self.assertEqual(before,{k:v["status"] for k,v in result.items()})
        with self.assertRaisesRegex(ValueError,"equipment basis"):
            c.rank_item_modifiers(result)

    def test_dated_replay_preserves_all_other_fields(self):
        self.assertEqual(self.replayed, set(self.observed_intervals))
        self.assertEqual(len(self.replayed), 140)
        self.assertNotIn("magic_bag_holding", self.replayed)
        saved=c.read(c.CATALOG,"id")
        for k, row in self.before_printed.items():
            before=self.pre_replay[k]
            self.assertEqual({f for f in row if row[f]!=before[f]},
                             {"related_capability"} if k in self.replayed else set())
        self.assertEqual(c.rank_bond_replay(self.pre_replay),saved)
        with self.assertRaisesRegex(ValueError,"dated replay baseline"):
            c.rank_bond_replay(saved)

    def test_earned_evidence_does_not_promote_an_item(self):
        self.assertEqual(len(self.earned_witnesses),8)
        self.assertIn("active item",self.earned_witnesses["magic_dwarven_thrower"])
        self.assertIn("feature spell",self.earned_witnesses["magic_pearl_power"])
        self.assertNotIn("magic_staff_healing",self.earned_witnesses)
        previous={k:v["status"] for k,v in self.pre_earned.items()}
        result=c.rank_earned_recipients(self.pre_earned)
        self.assertEqual(result,c.read(c.CATALOG,"id"))
        self.assertEqual(previous,{k:v["status"] for k,v in result.items()})
        with self.assertRaisesRegex(ValueError,"earned recipient baseline"):
            c.rank_earned_recipients(result)

    def test_observed_interval_gaps_are_evidence_only(self):
        self.assertEqual(set(self.observed_intervals),self.observed_copies)
        self.assertIn("verified offline",self.observed_intervals["magic_staff_healing"])
        self.assertIn("needs more",self.observed_intervals["magic_pearl_power"])
        self.assertIn("needs more",self.observed_intervals["magic_dwarven_thrower"])
        self.assertNotIn("magic_bag_holding",self.observed_intervals)
        self.assertEqual(c.rank_observed_intervals(self.pre_interval),c.read(c.CATALOG,"id"))
        with self.assertRaisesRegex(ValueError,"interval baseline"):
            c.rank_observed_intervals(self.pre_interval)

    def test_active_inventory_observations_preserve_held_status(self):
        self.assertEqual(self.observed_copies,self.conflicts)
        self.assertEqual(c.rank_active_items(self.pre_active),c.read(c.CATALOG,"id"))
        with self.assertRaisesRegex(ValueError,"active item baseline"):
            c.rank_active_items(self.pre_active)

    def test_conflicts_preserve_unknown_and_all_statuses(self):
        final=c.read(c.CATALOG,"id")
        self.assertEqual(self.conflicts,self.unbound)
        self.assertEqual(len(self.conflicts),140)
        self.assertEqual(c.rank_existing_copies(self.pre_conflicts),final)
        with self.assertRaisesRegex(ValueError,"existing copy baseline"):
            c.rank_existing_copies(self.pre_conflicts)

    def test_reviewed_copies_are_not_benefits(self):
        final=c.read(c.CATALOG,"id")
        reviewed={k for k,v in final.items() if " | reviewed copy verified" in v["related_capability"]}
        self.assertEqual(reviewed,{k for k,v in final.items() if v["source_family"]=="magic item"})
        self.assertEqual(len(reviewed),258)
        self.assertTrue(all(final[k]["status"]=="unassessed" for k in reviewed))
        self.assertIn("matches 3/12 offline",final["magic_staff_healing"]["related_capability"])
        self.assertIn("matches 0/12 offline",final["magic_dwarven_thrower"]["related_capability"])
        self.assertEqual(c.rank_reviewed_copies(self.pre_review),final)
        with self.assertRaisesRegex(ValueError,"review baseline"):
            c.rank_reviewed_copies(self.pre_review)

    def test_inventory_identity_is_not_live_coverage(self):
        self.assertEqual(self.unbound,self.intervals)
        self.assertEqual(len(self.unbound),140)
        self.assertEqual(c.rank_inventory_identity(self.pre_inventory), c.read(c.CATALOG,"id"))
        with self.assertRaisesRegex(ValueError,"inventory baseline"):
            c.rank_inventory_identity(self.pre_inventory)

    def test_instance_events_evidence_only(self):
        self.assertEqual(self.capacity,self.intervals)
        with self.assertRaisesRegex(ValueError,"instance evidence"):
            c.rank_instance_events(self.pre_intervals,set())
        self.assertEqual(c.rank_instance_events(self.pre_intervals,self.capacity),c.read(c.CATALOG,"id"))

    def test_capacity_evidence_only(self):
        self.assertEqual(self.capacity,{k for k,v in self.headings.items() if v!="no attunement in heading"})
        self.assertEqual(len(self.capacity),140)
        self.assertEqual(c.rank_capacity(self.pre_capacity),c.read(c.CATALOG,"id"))
        with self.assertRaisesRegex(ValueError,"capacity baseline"):
            c.rank_capacity(self.pre_capacity)

    def test_printed_item_requirements(self):
        self.assertEqual(self.recipient_items,{k for k,v in self.headings.items() if v=="restricted attunement"})
        self.assertEqual(len(self.headings), 258)
        self.assertEqual(Counter(self.headings.values()), {
            "attunement required":119, "restricted attunement":21,
            "no attunement in heading":118})
        self.assertEqual(self.headings["magic_amulet_health"], "attunement required")
        self.assertEqual(self.headings["magic_staff_healing"], "restricted attunement")
        self.assertEqual(self.headings["magic_bag_holding"], "no attunement in heading")
        self.assertEqual(sum(self.items[k]["kind"]!="magic item" for k in self.headings),10)
        self.assertEqual(c.rank_attunement(self.pre_header),c.read(c.CATALOG,"id"))
        with self.assertRaisesRegex(ValueError,"item baseline"):
            c.rank_attunement(self.pre_header)

    def setUp(self):
        self.items = c.read(c.CATALOG, "id")
        for row in self.items.values():
            if row["related_capability"].startswith(("printed attack ", "sequence screen ")):
                row["related_capability"] = ""
        self.before_printed = {k: dict(v) for k, v in self.items.items()}
        marker=" | placed bonuses replayed in isolated Combat"
        self.placed={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for k in self.placed:
            row=self.items[k]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.before_placed={k:dict(v) for k,v in self.items.items()}
        marker=" | both dated equipment readers checked offline"
        self.compared={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for k in self.compared:
            row=self.items[k]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.before_comparison={k:dict(v) for k,v in self.items.items()}
        marker=" | observed equipment totals verified offline"
        self.observed_totals={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for k in self.observed_totals:
            row=self.items[k]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.pre_totals={k:dict(v) for k,v in self.items.items()}
        self.bonuses={}
        for k,row in self.items.items():
            base,marker,terms=row["related_capability"].partition(" | compiled item terms only · ")
            if marker:
                self.bonuses[k]=terms
                row["related_capability"]=base
        self.pre_bonus={k:dict(v) for k,v in self.items.items()}
        marker=" | dated start and release replayed offline"
        self.replayed={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for k in self.replayed:
            row=self.items[k]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.pre_replay={k:dict(v) for k,v in self.items.items()}
        self.earned_witnesses={}
        for marker in (" | earned feature spell qualifies offline",
                       " | independent active item qualifies offline"):
            for k,row in self.items.items():
                if row["related_capability"].endswith(marker):
                    self.earned_witnesses[k]=marker
                    row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.pre_earned={k:dict(v) for k,v in self.items.items()}
        self.observed_intervals={}
        for marker in (" | focused interval needs more than class evidence",
                       " | focused interval verified offline with reviewed copy"):
            for k,row in self.items.items():
                if row["related_capability"].endswith(marker):
                    self.observed_intervals[k]=marker
                    row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.pre_interval={k:dict(v) for k,v in self.items.items()}
        marker=" | observed capacity compared across readers"
        self.observed_copies={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for k in self.observed_copies:
            row=self.items[k]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.pre_active={k:dict(v) for k,v in self.items.items()}
        marker=" | conflicting active copies held offline"
        self.conflicts={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for k in self.conflicts:
            row=self.items[k]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.pre_conflicts={k:dict(v) for k,v in self.items.items()}
        marker=" | reviewed copy verified"
        for row in self.items.values():
            if marker in row["related_capability"]:
                label=row["related_capability"].split(marker)[0]
                if "magic_item_attunement" in row["concept_refs"].split("|"):
                    label+=" | live copy binding absent"
                row["related_capability"]=label
        self.pre_review={k:dict(v) for k,v in self.items.items()}
        marker=" | live copy binding absent"
        self.unbound={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for k in self.unbound:
            row=self.items[k]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.pre_inventory={k:dict(v) for k,v in self.items.items()}
        marker=" | focused interval and exits verified offline"
        self.intervals={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for k in self.intervals:
            row=self.items[k]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.pre_intervals={k:dict(v) for k,v in self.items.items()}
        marker=" | instance capacity verified offline"
        self.capacity={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for k in self.capacity:
            row=self.items[k]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.pre_capacity={k:dict(v) for k,v in self.items.items()}
        marker=" | recipient alternatives compiled | recipient evidence verified offline"
        self.recipient_items={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for k in self.recipient_items:
            row=self.items[k]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.headings={}
        for key,row in self.items.items():
            old,marker,value=row["related_capability"].partition(" | printed item / ")
            if marker:
                self.headings[key]=value
                row["related_capability"]=old
        self.pre_header={k:dict(v) for k,v in self.items.items()}
        marker=" | distinct payer options verified offline"
        self.reader_routes={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for key in self.reader_routes:
            row=self.items[key]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.pre_routes={k:dict(v) for k,v in self.items.items()}
        marker=" | directed payment terms compiled"
        self.directed={k for k,v in self.items.items() if v["related_capability"].endswith(marker)}
        for key in self.directed:
            row=self.items[key]
            row["related_capability"]=row["related_capability"].removesuffix(marker)
        self.pre_directed={k:dict(v) for k,v in self.items.items()}
        self.mixed_casting={}
        for key,row in self.items.items():
            old,marker,values=row["related_capability"].partition(" | mixed source probes / ")
            if marker:
                self.mixed_casting[key]=values
                row["related_capability"]=old
        self.pre_mixed_casting={k:dict(v) for k,v in self.items.items()}
        self.accounts={}
        for key,row in self.items.items():
            old,marker,values=row["related_capability"].partition(" | independent account verified / ")
            if marker:
                self.accounts[key]=values
                row["related_capability"]=old
        self.pre_accounts={k:dict(v) for k,v in self.items.items()}
        self.members={}
        for key,row in self.items.items():
            old,marker,values=row["related_capability"].partition(" | observed membership checked across 160 class levels")
            if marker:
                self.members[key]=values
                row["related_capability"]=old
        self.pre_members={k:dict(v) for k,v in self.items.items()}
        self.class_sources={}
        for key,row in self.items.items():
            old,marker,values=row["related_capability"].partition(" | ordinary class rank counts / ")
            if marker:
                self.class_sources[key]=values
                row["related_capability"]=old
        self.pre_class_sources={k:dict(v) for k,v in self.items.items()}
        self.worker_keys=set()
        for key,row in self.items.items():
            old,marker,_=row["related_capability"].partition(" | base casting values verified in the installed rank worker")
            if marker:
                self.worker_keys.add(key)
                row["related_capability"]=old
        self.pre_worker_casting={k:dict(v) for k,v in self.items.items()}
        self.casting=set()
        for key,row in self.items.items():
            old,marker,_=row["related_capability"].partition("ordinary class casting values / base attack and save DC compiled")
            if marker:
                self.casting.add(key)
                row["related_capability"]=old.removesuffix(" | ")
        self.pre_casting={k:dict(v) for k,v in self.items.items()}
        self.retained=set()
        for key,row in self.items.items():
            old,marker,_=row["related_capability"].partition("retained allowance verified across rank and refresh proposals")
            if marker:
                self.retained.add(key)
                row["related_capability"]=old.removesuffix(" | ")
        self.pre_retained={k:dict(v) for k,v in self.items.items()}
        self.option_sources=set()
        for key,row in self.items.items():
            old,marker,_=row["related_capability"].partition("qualified local allowance and check contributions verified")
            if marker:
                self.option_sources.add(key)
                row["related_capability"]=old.removesuffix(" | ")
        self.pre_option_worker={k:dict(v) for k,v in self.items.items()}
        self.mastery_domains=set()
        for key,row in self.items.items():
            old,marker,_=row["related_capability"].partition("ranked item choices and exchange limits verified")
            if marker:
                self.mastery_domains.add(key)
                row["related_capability"]=old.removesuffix(" | ")
        self.pre_mastery_domains={k:dict(v) for k,v in self.items.items()}
        self.equipment_training=set()
        for key,row in self.items.items():
            old,marker,_=row["related_capability"].partition("equipment training sources verified across class order and choices")
            if marker:
                self.equipment_training.add(key)
                row["related_capability"]=old.removesuffix(" | ")
        self.pre_equipment_training={k:dict(v) for k,v in self.items.items()}
        self.windows=set()
        for key,row in self.items.items():
            old,marker,_=row["related_capability"].partition("branch option with verified replacement window")
            if marker:
                self.windows.add(key)
                row["related_capability"]=old.removesuffix(" | ")
        self.pre_windows={k:dict(v) for k,v in self.items.items()}
        self.alternatives=set()
        for key,row in self.items.items():
            old,marker,_=row["related_capability"].partition("earned option or prerequisite")
            if marker:
                self.alternatives.add(key)
                row["related_capability"]=old.removesuffix(" | ")
        self.pre_alternatives={k:dict(v) for k,v in self.items.items()}
        self.observations=set()
        for key,row in self.items.items():
            old,marker,_=row["related_capability"].partition("observed collection subset")
            if marker:
                self.observations.add(key)
                row["related_capability"]=old.removesuffix(" | ")
        self.pre_observations={k:dict(v) for k,v in self.items.items()}
        self.book=set()
        for key,row in self.items.items():
            old,marker,_=row["related_capability"].partition("collection acquisition windows")
            if marker:
                self.book.add(key)
                row["related_capability"]=old.removesuffix(" | ")
        self.pre_book={k:dict(v) for k,v in self.items.items()}
        self.fixed=[]
        for row in self.items.values():
            old,marker,label=row["related_capability"].partition("earned list / ")
            if marker:
                self.fixed.append(label)
                row["related_capability"]=old.removesuffix(" | ")
        self.pre_fixed={k:dict(v) for k,v in self.items.items()}
        self.changes=[]
        for row in self.items.values():
            old,marker,label=row["related_capability"].partition("cantrip change / ")
            if marker:
                self.changes.append(label)
                row["related_capability"]=old.removesuffix(" | ")
        self.rosters = {k:dict(v) for k,v in self.items.items()}
        for row in self.items.values():
            text = row["related_capability"]
            if "ordinary roster / " in text:
                row["related_capability"] = text.partition("ordinary roster / ")[0].removesuffix(" | ")
        self.before_roster = {k:dict(v) for k,v in self.items.items()}
        self.joined = {k:dict(v) for k,v in self.items.items()}
        for row in self.items.values():
            row["related_capability"]=row["related_capability"].partition(" | earned training / ")[0]
        self.earned = {k:dict(v) for k,v in self.items.items()}
        for row in self.items.values():
            row["related_capability"]=row["related_capability"].partition(" | mixed history / ")[0]
        self.mixed = {k:dict(v) for k,v in self.items.items()}
        for row in self.items.values():
            row["related_capability"]=row["related_capability"].partition(" | mixed awards / ")[0]
        self.acquisition = {k:dict(v) for k,v in self.items.items()}
        for row in self.items.values():
            row["related_capability"]=row["related_capability"].partition(" | acquisition replay / ")[0]
        self.history = {k:dict(v) for k,v in self.items.items()}
        for row in self.items.values():
            row["related_capability"]=row["related_capability"].partition(" | earned growth / ")[0]
        self.increments = {k:dict(v) for k,v in self.items.items()}
        for row in self.items.values():
            row["related_capability"]=row["related_capability"].partition("score advancement / ")[0].removesuffix(" | ")
        self.elections = {k:dict(v) for k,v in self.items.items()}
        for row in self.items.values():
            row["related_capability"]=row["related_capability"].partition("elective replay / ")[0].removesuffix(" | ")
        self.awards = {k:dict(v) for k,v in self.items.items()}
        for row in self.items.values():
            row["related_capability"]=row["related_capability"].partition("training grant replay / ")[0].removesuffix(" | ")
        self.current = {k:dict(v) for k,v in self.items.items()}
        for row in self.items.values():
            row["related_capability"]=row["related_capability"].partition("starting skill replay / ")[0].removesuffix(" | ")
        self.base = {k:dict(v) for k,v in self.items.items()}
        for row in self.items.values():
            if "starting score replay / " in row["related_capability"]:
                row["related_capability"] = row["related_capability"].partition("starting score replay / ")[0].removesuffix(" | ")
        for row in self.items.values():
            if "funding replay / " in row["related_capability"]:
                row["related_capability"] = row["related_capability"].partition("funding replay / ")[0].removesuffix(" | ")
            if "limit replay / " in row["related_capability"]:
                row["related_capability"] = row["related_capability"].partition("limit replay / ")[0].removesuffix(" | ")
            if row["related_capability"].startswith(("rank coordinates / ","entry score replay / ","slot capacity replay / ","selection replay / ","change replay / ","milestone replay / ","growth replay / ","option replay / ","class save replay / ")):
                row["related_capability"] = ""
        self.spells = {k: v for k, v in self.items.items() if v["kind"] == "spell"}
        self.held = {k: v for k, v in self.spells.items() if v["status"] == "held"}

        self.arms = {
            stage: json.loads(
                c.verified(
                    c.HERE.parent / c.family_folder(stage) / (stage + "-receipt.json"),
                    pin,
                )
            )
            for stage, pin in c.LINKED.items()
        }
        self.qualified = list(self.arms.values())[-1]["qualified"]

    def test_rank_axes_preserve_prior_credits(self):
        self.assertEqual(sha256(c.encode(self.items).encode()).hexdigest(),
                         "94b969ebf934edc1f2403904a8f8c15ccb42b0ca1ad687a92aed5ebc3445e7b9")
        restored = c.rank_axes(self.items)
        self.assertEqual(sha256(c.encode(self.base).encode()).hexdigest(),
                         "a9e10be0b8f0053e75357c0b46197a87ae7af4ffc07f06fc3a944ee9f11b3df0")
        self.assertEqual(sum("starting skill replay / " in r["related_capability"] for r in self.current.values()),51)
        self.assertEqual(sha256(c.encode(self.current).encode()).hexdigest(),
                         "0e437f5eab8a0d9c1290f6b9e68d4be7b02927c6ed5605fff0bf47fb12eae918")
        self.assertEqual(sum("training grant replay / " in row["related_capability"] for row in self.awards.values()),44)
        self.assertEqual(sha256(c.encode(self.awards).encode()).hexdigest(),
                         "76d646ab202c3b6954e1f00094f1cbfe309925bb2b9f734acaadb1ebe13a282d")
        self.assertEqual(sum("elective replay / " in row["related_capability"] for row in self.elections.values()),64)
        self.assertEqual(sum("elective replay / exceptional source held" in row["related_capability"] for row in self.elections.values()),4)
        self.assertEqual(sha256(c.encode(self.elections).encode()).hexdigest(),
                         "7d923612ecdc4ddeb00edbe5bc47e946791f97e46835a69760524f76d54712df")
        self.assertEqual(sum("score advancement / " in row["related_capability"] for row in self.increments.values()),16)
        self.assertEqual(sha256(c.encode(self.acquisition).encode()).hexdigest(),
                         "c2607b2a8b8a64abb0c1554e60624845d49ac069630a0fb0cbb01da4db1d9bdf")
        self.assertEqual(sum("mixed awards / " in row["related_capability"] for row in self.mixed.values()),60)
        for row in self.mixed.values():
            if "elective replay / exceptional source held" in row["related_capability"]:
                self.assertNotIn("mixed awards / ",row["related_capability"])
        self.assertEqual(sum("acquisition replay / " in row["related_capability"] for row in self.acquisition.values()),56)
        self.assertEqual(sha256(c.encode(self.history).encode()).hexdigest(),
                         "7fd3b00a1bf12115869a497fada9a0b731f82db0b2b2e2da868312637de9ba52")
        self.assertEqual(sum("earned growth / " in row["related_capability"] for row in self.history.values()),8)
        self.assertEqual(sha256(c.encode(self.increments).encode()).hexdigest(),
                         "2e8c01ffea2eb6c2c91b72079fed7554565d5969e99a70422ff0cd5e82959e15")
        actual = self.base
        evidence={}
        for key,row in actual.items():
            prev,sep,role=row["related_capability"].partition("starting score replay / ")
            if sep:
                evidence[key]=role
                row["related_capability"]=prev.removesuffix(" | ")
        self.assertEqual(Counter(evidence.values()),Counter(domain=4,assignment=1,dimensions=1,generate=1,adjust=1,lookup=1))
        self.assertEqual(sha256(c.encode(actual).encode()).hexdigest(),
                         "4ffa49330f709e65c2a57c0dae2636c90089b8b0d05072cd3f9f4523c4509bb5")
        from evals.semantic_lifting.srd_effects.composition.foundations.rank_allowances.oracle import COLUMNS
        linked=set()
        for key,row in actual.items():
            old,sep,term=row["related_capability"].partition("funding replay / ")
            if sep:
                linked.add(key)
                row["related_capability"]=old.removesuffix(" | ")
        self.assertEqual(linked,{"fighter_second_wind","rage_entry","orc_adrenaline_rush","ranger_favored_enemy","gnome_forest"})
        self.assertEqual(sha256(c.encode(actual).encode()).hexdigest(),
                         "d794d64ae4025598839b61a623e0f45fcedccd7179849581a7bb4e34f01fed39")
        self.assertEqual(c.encode(c.rank_option_revisions(c.rank_option_worker(c.rank_mastery_domains(c.rank_equipment_training(c.rank_windows(c.rank_alternatives(c.rank_observations(c.rank_collections(c.rank_fixed(c.rank_free_changes(c.rank_roster(c.rank_joining(c.rank_mixed_history(c.rank_mixed_awards(c.rank_acquisition(c.rank_gain_history(c.rank_advances(c.rank_feat_choices(c.rank_grant_choices(c.rank_skills(c.rank_scores(c.rank_funding({k:dict(v) for k,v in actual.items()}))))))))))))))))))))))),c.CATALOG.read_text())
        limits={}
        for key,row in actual.items():
            old,sep,column=row["related_capability"].partition("limit replay / ")
            if sep:
                limits[row["feature_owner"]]=(column,key)
                row["related_capability"]=old.removesuffix(" | ")
        self.assertEqual(limits,COLUMNS)
        self.assertEqual(sha256(c.encode(actual).encode()).hexdigest(),
                         "9f4c744e25809f5055c5153ec14d243d57f097362110a8fc409bfea7ca71c2e2")
        training={}
        for key,row in actual.items():
            if row["related_capability"].startswith("class save replay / "):
                self.assertEqual(row["status"],"unassessed")
                training[key]=row["related_capability"].split(" / ")[1]
                row["related_capability"]=""
        basis=json.loads((c.HERE.parent/"foundations/rank_training/roles.json").read_bytes())["basis"]
        expected={v:k for k,v in basis.items() if k not in ("total","modifier")}
        expected.update({k:"axis" for k in "strength dexterity constitution intelligence wisdom charisma".split()})
        expected.update(rogue_slippery_mind="passive",monk_disciplined_survivor="passive")
        self.assertEqual(training,expected)
        self.assertEqual(sha256(c.encode(actual).encode()).hexdigest(),
                         "ed92e9ff8cae7075278041617819d7ccef60d6dd9a6f44550fa39290dd4108f4")
        offered=set()
        for row in actual.values():
            if row["related_capability"].startswith("option replay / "):
                self.assertEqual((row["kind"],row["status"]),("subclass","unassessed"))
                owner=row["related_capability"].split(" / ")[1]
                self.assertEqual(row["name"].split()[0].lower(),owner)
                self.assertTrue(row["related_capability"].endswith(" / due at 3"))
                offered.add(owner)
                row["related_capability"]=""
        self.assertEqual(len(offered),12)
        self.assertEqual(sha256(c.encode(actual).encode()).hexdigest(),
                         "35fcd60ef85281cc525932a8ac0f89a1ec0be5105c5f5b4dbd1e375736351e4c")
        roles=json.loads((c.HERE.parent/"foundations/rank_growth/roles.json").read_bytes())["basis"]
        growth={}
        for key,row in actual.items():
            if row["related_capability"].startswith("growth replay / "):
                self.assertEqual(row["status"],"unassessed")
                growth[key]=row["related_capability"].split(" / ")[1]
                row["related_capability"]=""
        self.assertEqual(growth,{key:role for role,key in roles.items()})
        self.assertEqual(sha256(c.encode(actual).encode()).hexdigest(),
                         "3d491c829308dc21dec9c8a5040fd8c742b591d30e753adfc3c260bfb0f4d214")
        schedules=set()
        for row in actual.values():
            if row["related_capability"].startswith("milestone replay / "):
                self.assertEqual(row["status"],"unassessed")
                self.assertEqual(row["related_capability"],"milestone replay / "+row["feature_owner"]+" / choice at 3")
                schedules.add(row["feature_owner"])
                row["related_capability"]=""
        self.assertEqual(len(schedules),12)
        self.assertEqual(sha256(c.encode(actual).encode()).hexdigest(),
                         "b03550451a6b3cf0efa94dcfa515bb0de617dd7e329cb3e64b70430ea18548a8")
        changes=Counter()
        for row in actual.values():
            if row["related_capability"].startswith("change replay / "):
                changes[row["related_capability"].split(" / ")[1]]+=1
                self.assertEqual(row["status"],"unassessed")
                row["related_capability"]=""
        self.assertEqual(changes,dict(object=8,summary=8))
        self.assertEqual(sha256(c.encode(actual).encode()).hexdigest(),
                         "735d9a068d9c71bb3dbd75067243269d3255e79c7478f9b8ed9f1d0d1a452d20")
        selection=Counter()
        for row in actual.values():
            if row["related_capability"].startswith("selection replay / "):
                selection[row["related_capability"].split(" / ")[1]]+=1
                self.assertEqual(row["status"],"unassessed")
                row["related_capability"]=""
        self.assertEqual(selection,dict(list=74,limits=8,scope=1,higher=1))
        self.assertEqual(sha256(c.encode(actual).encode()).hexdigest(),
                         "424a63cc4e7afd76fd7ec2b31c47be5c332cfbdc1631f53ec068b8ea84fd5851")
        pool=Counter()
        for row in actual.values():
            if row["related_capability"].startswith("slot capacity replay / "):
                pool[row["related_capability"].split(" / ")[1]]+=1
                self.assertEqual(row["status"],"unassessed")
                row["related_capability"]=""
        self.assertEqual(pool,dict(contributes=7,independent=1,policy=1,schedule=1,scope=1))
        self.assertEqual(sha256(c.encode(actual).encode()).hexdigest(),
                         "e0df6bd79cae39d247495192438a1b9771730307b9dc2a99942dcad4cb1c4f48")
        counts=Counter()
        for row in actual.values():
            if row["related_capability"].startswith("entry score replay / "):
                counts[row["related_capability"].split(" / ")[1]]+=1
                self.assertEqual(row["status"],"unassessed")
                row["related_capability"]=""
        self.assertEqual(counts,dict(group=12,source=12,traits=12,threshold=1,overview=1))
        self.assertEqual(sha256(c.encode(actual).encode()).hexdigest(),
                         "8ae51343e362fb39ea57362a189985a2552f3761550a28acb89a4d3dfdd98c6a")
        self.assertEqual(restored, actual)
        self.assertEqual(sum(row["related_capability"].startswith("rank coordinates / ")
                             for row in restored.values()), 20)

    def before_host(self, rows):
        historical = io.StringIO()
        writer = csv.DictWriter(
            historical, [f for f in c.FIELDS if f not in c.HOST_FIELDS + ["joint_program_sha256"]],
            lineterminator="\n", extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(rows.values())
        return historical.getvalue().encode()

    def test_host_evidence_preserves_every_offline_verdict(self):
        self.assertEqual(sha256(self.before_host(self.items)).hexdigest(),
                         "c7f717bd7d63b99434f7aecbcfa2db3b63b46d7db9f382f8014b3e5ab1937661")
        draft = {k: {f: v for f, v in row.items() if f not in c.HOST_FIELDS + ["joint_program_sha256"]}
                 for k, row in self.items.items()}
        previous = c.host_coverage(draft)
        self.assertEqual(sha256(c.encode(previous, fields=c.PRE_JOINT_FIELDS).encode()).hexdigest(),
                         "f8706de36394d4b87e2d48e2bc1279721fe1d7b3f004f617ab613fb2b743ca33")
        c.equipment_host(previous)
        self.assertEqual(sum("shared" in r["buddy_route"] for r in draft.values()), 45)
        self.assertEqual(sum("funding" in r["buddy_route"] for r in draft.values()), 9)
        self.assertEqual(sum(bool(r["buddy_evidence"]) for r in draft.values()), 88)
        self.assertTrue(all(bool(r["buddy_route"]) == (r["kind"] in ("spell", "weapon", "gear"))
                            for r in draft.values()))
        self.assertEqual(sum(r["buddy_evidence"].endswith(" projected") for r in draft.values()), 18)
        self.assertEqual(sha256(c.encode(draft, fields=c.PRE_JOINT_FIELDS).encode()).hexdigest(),
                         "ffcc86919b3889a34215b888e33aa92a59cb0c61791ff062549683533948d3f4")
        c.action_host(draft)
        self.assertEqual(sha256(c.encode(draft, fields=c.PRE_JOINT_FIELDS).encode()).hexdigest(),
                         "fbd8112529ddb125a597ca6e63dee15ae258fe49c00e802d8d8ace6579366227")
        self.assertEqual(c.graph_composition(draft), self.items)
        self.assertEqual(sum(bool(r["joint_program_sha256"]) for r in draft.values()), 174)
        claims = [r for r in draft.values() if r["status"] in ("constructed", "partial")]
        self.assertTrue(all(r["buddy_route"] for r in claims))
        self.assertEqual(len(claims), 235)
        self.assertEqual(sum(bool(r["buddy_evidence"]) for r in draft.values()), 112)
        key = next(k for k, r in draft.items() if r["kind"] == "weapon")
        with self.assertRaisesRegex(ValueError, "equipment scope drift"):
            c.equipment_host({k: r for k, r in draft.items() if k != key})
        key = next(k for k, r in draft.items() if "shared" in r["buddy_route"])
        draft[key]["status"] = "partial"
        with self.assertRaisesRegex(ValueError, "shared spell proof drift"):
            c.host_coverage(draft)

    def before_locator_repair(self, rows):
        # These twelve subjects had no locator column entries in the earlier index.
        subjects = {
            "spell_" + suffix for suffix in (
                "animal_friendship_damage_end", "animal_friendship_effect_partial",
                "charm_monster", "charm_monster_effect", "dancing_lights", "demiplane",
                "heat_metal", "knock", "message", "moonbeam", "planar_binding", "shield_effect",
            )
        }
        return {k: dict(row, locator_refs="" if k in subjects else row["locator_refs"])
                for k, row in rows.items()}

    def test_only_the_missing_locators_changed(self):
        before = self.before_locator_repair(self.items)
        self.assertEqual(sha256(self.before_host(before)).hexdigest(),
                         "03e84c26db74aba709c18eb796f1757a23ee8910cfb0d682b51eef5d16116146")
        proof = json.loads(c.verified(
            c.HERE.parent / "foundations/source_locators/summary.json", c.LOCATOR_PROOF
        ))
        total = 0
        for k, row in self.items.items():
            if row == before[k]:
                continue
            refs = row["locator_refs"].split("|")
            self.assertTrue(all(v.startswith("pdf:") for v in refs))
            self.assertEqual(set(refs).intersection(row["source_refs"].split("|")), set())
            total += len(refs)
        self.assertEqual(total, proof["stats"]["restored"])

    def test_class_feature_occurrences_are_indexed_as_evidence(self):
        proof = json.loads(c.verified(
            c.HERE.parent / "foundations/class_features/summary.json", c.FEATURE_PROOF
        ))
        report = proof["report"]
        indexed = {k: r for k, r in self.items.items() if r["feature_anchor"]}
        self.assertEqual(len(indexed), report["records"])
        self.assertEqual(len({r["feature_anchor"] for r in indexed.values()}), report["headings"])
        self.assertEqual(indexed["fighter_action_surge"]["feature_ranks"], "2|17")
        self.assertEqual(indexed["champion_improved_critical"]["feature_owner"], "champion")
        for row in indexed.values():
            self.assertTrue(row["feature_heading"])
            self.assertIn(row["feature_owner"], self.items)
            self.assertIn(row["definition_owner"], ("", row["feature_owner"]))
            ranks = list(map(int, row["feature_ranks"].split("|")))
            self.assertEqual(ranks, sorted(set(ranks)))
            self.assertTrue(1 <= ranks[0] <= ranks[-1] <= 20)
        self.assertEqual(sha256(self.pre_features(self.items)).hexdigest(),
                         "2685ed3345c2bf99897adaef69499381af308ceafda1b1b732ed544ebfc05c0f")

    def pre_features(self, rows):
        historical = io.StringIO()
        writer = csv.DictWriter(
            historical, [f for f in c.FIELDS if f not in c.FEATURE_FIELDS + c.HOST_FIELDS + ["joint_program_sha256"]],
            lineterminator="\n", extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(self.before_locator_repair(rows).values())
        return historical.getvalue().encode()

    def test_advancement_is_table_proof_only(self):
        proof = json.loads(c.verified(
            c.HERE.parent / "foundations/advancement/summary.json", c.ADVANCEMENT_PROOF
        ))
        targets = {k for k, r in self.items.items() if r["roles"].startswith("progression|")}
        self.assertEqual(targets, proof["measurements"].keys())
        self.assertEqual(sum(i["cells"] for i in proof["measurements"].values()), 2720)
        self.assertEqual(sum(i["absent"] for i in proof["measurements"].values()), 547)
        draft = {k: dict(row) for k, row in self.items.items()}
        for key in targets:
            row = draft[key]
            self.assertEqual(row["status"], "unassessed")
            self.assertFalse(row["program_sha256"])
            row.update(roles="", basis="graph identity only",
                       remaining="mechanical obligations, execution and live proof")
        self.assertEqual(sha256(self.pre_features(draft)).hexdigest(),
                         "643147954337e6f0f2cb97bb35b0ed67b5a3e7b0c24a5e019d9410a7d1f8bc2e")
        self.assertEqual(c.advancement(draft), self.items)
        del draft["multi_spell_slot_table"]
        with self.assertRaisesRegex(ValueError, "progression coverage"):
            c.advancement(draft)

    def test_graph_index_and_printed_owners(self):
        proof = json.loads(c.verified(
            c.HERE.parent / "foundations/components/summary.json", c.COMPONENT_PROOF
        ))
        new = Counter()
        markers = set()
        selected = {}
        counts = Counter()
        for k, row in self.items.items():
            if row["reader"] == "components":
                new[row["graph_record"]] += 1
                self.assertEqual(row["status"], "unassessed")
                self.assertFalse(row["program_sha256"] or row["binding_proof"])
            for link in filter(None, row["related_records"].split("|")):
                self.assertIn(link.split("=", 1)[1], self.items)
            for ref in filter(None, row["concept_refs"].split("|")):
                self.assertIn(ref, self.items)
            owner = row["component_owner"]
            if not owner:
                self.assertFalse(row["printed_components"] or row["component_state"])
                continue
            self.assertIn(self.items[owner]["source_family"], {"monster", "embedded creature"})
            self.assertIn("component_of=" + owner, row["related_records"].split("|"))
            if row["definition_owner"]:
                self.assertEqual(owner, row["definition_owner"])
            marks = row["printed_components"].split("|")
            self.assertEqual(row["component_state"], "individual" if len(marks)==1 else "bundled")
            counts[row["component_state"]] += len(marks)
            for mark in marks:
                pos = mark.split(" ")[0]
                self.assertNotIn(pos, markers)
                markers.add(pos)
            selected[k] = owner
        self.assertEqual(new, proof["new_records"])
        self.assertEqual(len(selected), proof["linked"])
        self.assertEqual(len(markers), proof["stats"]["labels"])
        self.assertEqual(counts, {"individual": 1330, "bundled": 6})
        self.assertEqual(len(self.items), proof["stats"]["nodes"] + proof["outside"])
        self.assertEqual(sum(bool(r["graph_record"]) for r in self.items.values()), 5602)
        self.assertEqual(selected["wolf_bite_364"], "wolf_364")
        self.assertEqual(selected["succubus_incubus_331"], "succubus_331")

    def test_prior_projection_is_reversible(self):
        records = {k: dict(r) for k, r in self.items.items() if r["reader"] != "components"}
        changed = [r for r in records.values() if r["previous_owner"]]
        self.assertEqual(len(changed), 1)
        row = changed[0]
        self.assertEqual(row["previous_owner"], "monster_incubus_301")
        self.assertEqual(row["ownership_basis"], "statblock")
        old, new = records[row["previous_owner"]], records[row["definition_owner"]]
        old["evidence_members"] = c.joined([*filter(None, old["evidence_members"].split("|")), row["id"]])
        new["evidence_members"] = c.joined(set(new["evidence_members"].split("|")) - {row["id"]})
        row.update(definition_owner=old["id"], ownership_basis="context")
        historical = io.StringIO()
        writer = csv.DictWriter(
            historical, [f for f in c.FIELDS if f not in c.COMPONENT_FIELDS + c.FEATURE_FIELDS + c.HOST_FIELDS + ["joint_program_sha256"]],
            lineterminator="\n", extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(records.values())
        self.assertEqual(
            sha256(historical.getvalue().encode()).hexdigest(),
            "a745dac0452dd5ad74892342c04ba0ad5d5d1f4449f9448a28b58f93d66488e9"
        )

    def test_definitions_are_citations_not_admissions(self):
        proof = json.loads(c.verified(
            c.HERE.parent / "foundations/definitions/summary.json", c.DEFINITION_PROOF
        ))
        historical = io.StringIO()
        writer = csv.DictWriter(
            historical, [f for f in c.FIELDS if f not in c.DEFINITION_FIELDS + c.COMPONENT_FIELDS + c.FEATURE_FIELDS + c.HOST_FIELDS + ["joint_program_sha256"]],
            lineterminator="\n", extrasaction="ignore"
        )
        writer.writeheader()
        families, assignments, members = Counter(), Counter(), {}
        extra = progressions = 0
        for key, row in self.items.items():
            if row["reader"] == "definitions":
                extra += 1
                self.assertEqual(row["status"], "unassessed")
                self.assertTrue(row["source_family"])
                self.assertFalse(row["program_sha256"] or row["binding_proof"])
            elif row["reader"] != "components":
                writer.writerow(row)
            if row["source_family"]:
                families[row["source_family"]] += 1
                self.assertTrue(row["source_title"] and row["source_location"])
            if row["source_family"] == "class":
                self.assertEqual(row["progression_table"], key + "_progression")
                progressions += 1
            owner = row["definition_owner"]
            self.assertEqual(bool(owner), row["kind"].endswith(" evidence"))
            if owner:
                self.assertIn(owner, self.items)
                assignments[row["ownership_basis"]] += 1
                if owner != key:
                    members.setdefault(owner, []).append(key)
                else:
                    self.assertEqual(row["ownership_basis"], "root")
        for key, row in self.items.items():
            self.assertEqual(row["evidence_members"], c.joined(members.get(key, [])))
        self.assertEqual(families, proof["population"])
        self.assertEqual(assignments.pop("statblock"), 1)
        assignments["context"] += 1  # reconstruct the prior assignment counts
        self.assertEqual(assignments, proof["assignment"])
        self.assertEqual((extra, progressions, sum(assignments.values())), (698, 12, 1292))
        self.assertEqual(
            sha256(historical.getvalue().encode()).hexdigest(),
            "5ee1463f72406c145331e3a9892a3104cff630392fabeaf782d4c589a187e25d"
        )

    def test_binding_keeps_sources_and_holds(self):
        prior = {k: {f: v for f,v in r.items() if f != "binding_proof"}
                 for k,r in self.items.items()}
        c.binding(prior)
        self.assertEqual(prior,self.items)
        self.assertIn("Druid/funded/Forest Gnome", prior["spell_speak_with_animals"]["binding_proof"])
        self.assertIn("Druid/funded/Druidic", prior["spell_speak_with_animals"]["binding_proof"])
        self.assertIn("Wizard/book only", prior["spell_burning_hands"]["binding_proof"])
        self.assertEqual(prior["equipment_weapon_dagger"]["binding_proof"].count("/strike"),3)
        del prior["spell_bless"]
        with self.assertRaisesRegex(ValueError,"binding population"):
            c.binding(prior)

    def test_conditional_proof_preserves_admission(self):
        prior = {k: {f: v for f, v in r.items() if f != "conditional_proof"}
                 for k, r in self.items.items()}
        light = {"Club", "Dagger", "Hand Crossbow", "Handaxe", "Light Hammer",
                 "Scimitar", "Shortsword", "Sickle"}
        nodes = {
            k: {"properties": "Light, Thrown" if row["name"] in light else "Loading"}
            for k, row in prior.items() if row["kind"] == "weapon"
        }
        c.conditional(nodes, prior)
        self.assertEqual(prior, self.items)
        self.assertEqual(
            {k for k, row in prior.items() if "#header:" in row["conditional_proof"]},
            {k for k, row in self.spells.items() if row["first_level_scope"]},
        )
        self.assertTrue(prior["magic_initiate"]["conditional_proof"].endswith("#source:38"))
        self.assertTrue(prior["equipment_weapon_dagger"]["conditional_proof"].endswith("#light:99"))
        self.assertTrue(prior["equipment_weapon_mace"]["conditional_proof"].endswith("#excluded:99"))
        nodes["equipment_weapon_mace"]["properties"] = "Light"
        with self.assertRaisesRegex(ValueError, "conditional population"):
            c.conditional(nodes, prior)

    def test_shared_proof_is_an_index_only(self):
        prior = {k: {f: v for f, v in r.items() if f != "shared_proof"}
                 for k, r in self.items.items()}
        c.shared(prior)
        self.assertEqual(prior, self.items)
        self.assertEqual(
            {k for k, row in prior.items() if "#actor:" in row["shared_proof"]},
            {k for k, row in prior.items() if row["first_level_scope"]},
        )
        self.assertTrue(prior["sleep"]["shared_proof"].endswith("#actor:2-27,103-121"))
        self.assertTrue(prior["opportunity_attack"]["shared_proof"].endswith("source:17"))
        self.assertFalse(prior["rogue_cunning_action"]["shared_proof"])

    def test_first_level_scope_is_not_execution(self):
        scoped = {
            k: v for k, v in self.items.items() if v["first_level_scope"]
        }
        spells = {k: v for k, v in scoped.items() if k in self.spells}
        self.assertEqual(len(spells), 84)
        self.assertEqual(sum(len(v["first_level_scope"].split("|")) for v in spells.values()), 211)
        self.assertEqual(
            Counter(v["status"] for v in spells.values()),
            dict(constructed=60, held=23, partial=1),
        )
        self.assertEqual(spells["sleep"]["first_level_scope"], "Bard|Sorcerer|Wizard")
        self.assertEqual(scoped["orc_adrenaline_rush"]["first_level_scope"], "Orc")
        self.assertEqual(scoped["magic_initiate"]["first_level_scope"], "origin feat")
        self.assertNotIn("rogue_cunning_action", scoped)
        self.assertEqual(
            Counter(v["kind"] for v in scoped.values() if v["kind"] in {"action", "weapon", "gear"}),
            dict(action=12, weapon=38, gear=82),
        )

    def test_activated(self):
        expected = {
            "ability_phb24_evasive_footwork": "constructed",
            "rogue_cunning_action": "constructed",
            "monk_patient_defense_free": "constructed",
            "monk_patient_defense_focus": "held",
            "fighter_tactical_shift": "held",
        }
        self.assertEqual(len(self.spells), 339)
        self.assertEqual(
            {k: v["status"] for k, v in self.items.items() if v["reader"] == "activated"},
            expected,
        )
        base = {k: {"status":"unassessed"} for k in list(expected)[1:]}
        c.activated(base)
        base.update({k: dict(kind="action") for k,v in self.items.items() if v["kind"]=="action"})
        c.standard(base)
        for key, row in base.items():
            if row.get("kind") == "action":
                for name in ("status", "basis", "remaining", "program_sha256"):
                    self.assertEqual(self.items[key][name], row[name])
                continue
            self.assertEqual(self.items[key]["status"], row["status"])
            self.assertEqual(self.items[key]["trace_sha256"], row.get("trace_sha256", ""))
            self.assertEqual(bool(row.get("remaining")), expected[key] != "constructed")

    def test_linked_observations(self):
        for stage, arm in self.arms.items():
            for k, reason in arm["held"].items():
                if k in self.held:
                    if c.interaction_stage(stage):
                        if stage != next(reversed(self.arms)):
                            continue
                        reason = reason.split(" among ")[0]
                    self.assertIn(stage + " / " + reason, self.held[k]["basis"])
                    for name, stop in arm.get("routes", {}).get(k, {}).items():
                        self.assertIn(f"{name}={stop}", self.held[k]["basis"])
            for k, proof in arm["qualified"].items():
                self.assertEqual(proof, self.qualified[k])

    def test_one_entry_per_identity(self):
        with c.CATALOG.open() as f:
            self.assertEqual(next(csv.reader(f)), c.FIELDS)
        self.assertTrue(
            all(
                set(v) == set(c.FIELDS) and v["source_refs"] and v["name"]
                for v in self.items.values()
            )
        )
        self.assertEqual(
            Counter(v["status"] for v in self.spells.values()),
            dict(constructed=165, partial=2, held=172),
        )
        self.assertEqual(
            {k for k, v in self.spells.items() if v["status"] == "partial"},
            {"spell_sunburst", "spell_hideous_laughter"},
        )
        self.assertIn("mechanics.action", self.spells["spell_divine_smite"]["roles"])
        extras = [v for k, v in self.items.items() if k not in self.spells]
        proof = json.loads(
            c.verified(
                c.HERE.parent / "direction/transfer-receipt.json", c.OFFER_TRANSFER
            )
        )
        funded = {r["id"]: r for r in extras if r["reader"] == "funding"}
        self.assertEqual(Counter(r["status"] for r in funded.values()), dict(constructed=4, held=2, partial=2))
        self.assertEqual(funded["orc_adrenaline_rush"]["status"], "constructed")
        self.assertTrue(all(bool(r["remaining"]) == (r["status"] != "constructed") for r in funded.values()))
        extras = [r for r in extras if r["id"] not in funded]
        adjusted = {v["id"]: v for v in extras if v["reader"] == "interventions"}
        self.assertEqual(len(adjusted), 2)
        for k, expected in c.interventions().items():
            self.assertEqual(adjusted[k]["status"], "partial")
            self.assertEqual(adjusted[k]["trace_sha256"], expected["trace_sha256"])
            self.assertEqual(adjusted[k]["program_sha256"], expected["program_sha256"])
        extras = [v for v in extras if v["id"] not in adjusted and v["reader"] != "activated"]
        offers = {v["id"]: v for v in extras if v["reader"] == "offers"}
        self.assertEqual(offers.keys(), proof["proofs"].keys())
        self.assertEqual(len(offers), 2)
        self.assertEqual(len({v["name"] for v in offers.values()}), 1)
        self.assertEqual(len({v["program_sha256"] for v in offers.values()}), 2)
        for k, v in offers.items():
            self.assertEqual(v["status"], "constructed")
            self.assertEqual(v["program_sha256"], proof["proofs"][k]["program"])
            self.assertEqual(v["trace_sha256"], proof["proofs"][k]["trace"])
            self.assertTrue(v["source_refs"] and v["roles"])
        equipment = {v["name"]: v for v in extras if v["kind"] == "weapon"}
        folder = c.HERE.parent / "equipment"
        first = json.loads(
            c.verified(folder / "control-receipt.json", c.EQUIPMENT_CONTROL)
        )
        final = json.loads(
            c.verified(folder / "transfer-receipt.json", c.EQUIPMENT_TRANSFER)
        )
        self.assertEqual(len(equipment), 38)
        self.assertEqual(len(first["trials"]), 6)
        self.assertEqual(equipment.keys(), final["trials"].keys())
        self.assertTrue(first["trials"].items() <= final["trials"].items())
        plans = [
            json.loads((folder / (stage + "-plan.json")).read_text())
            for stage in ("control", "transfer")
        ]
        self.assertEqual(plans[0]["freeze"], plans[1]["freeze"])
        self.assertEqual(plans[1]["evidence_sha256"], c.EQUIPMENT_CONTROL)
        self.assertEqual(list(plans[1]["changes"]), ["graph"])
        for name, row in equipment.items():
            trial = final["trials"][name]
            self.assertEqual(row["trace_sha256"], trial["trace"])
            self.assertEqual(row["program_sha256"], trial["program"])
            self.assertEqual(
                row["status"] == "constructed", trial["selected"] == "verified"
            )
            self.assertEqual(
                bool(row["remaining"]), trial["mastery"] in ("Graze", "Topple")
            )
        ordinary = [r for r in extras if r["reader"] == "standard"]
        self.assertEqual(len(ordinary), 12)
        self.assertEqual({r["kind"] for r in ordinary}, {"action"})
        self.assertEqual(len({r["program_sha256"] for r in ordinary}), 1)
        self.assertEqual(sum(r["status"] == "constructed" for r in ordinary), 6)
        self.assertTrue(all(bool(r["remaining"]) == (r["status"] == "partial") for r in ordinary))
        extras = [v for v in extras if v["reader"] != "standard"]
        self.assertEqual(self.items["action_attack"]["status"], "partial")
        gear = [v for v in extras if v["kind"] == "gear"]
        self.assertEqual(
            Counter(v["status"] for v in gear), dict(constructed=1, partial=4, held=77)
        )
        self.assertTrue(
            all(bool(v["remaining"]) == (v["status"] != "constructed") for v in gear)
        )
        self.assertTrue(
            all(bool(v["program_sha256"]) == (v["status"] != "held") for v in gear)
        )
        extras = [v for v in extras if v["kind"] != "gear" and v["reader"] not in ("definitions", "components")]
        extras = [
            v for v in extras if v["id"] not in offers and v["reader"] != "equipment"
        ]
        self.assertTrue(
            all(v["status"] == "unassessed" and not v["program_sha256"] for v in extras)
        )
        self.assertEqual(
            Counter(v["kind"] for v in extras),
            {
                "ability": 6,
                "action option": 101,
                "ability evidence": 463,
                "action or trait evidence": 817,
            },
        )
        for key in (
            "fighter_action_surge",
            "action_attack",
            "invocation_agonizing_blast",
            "assassin_cunning_action",
            "aboleth_tentacle",
            "ranger_relentless_hunter",
        ):
            self.assertIn(key, self.items)
        self.assertIn("list_evidence", self.items["wisdom"]["roles"])

    def test_history_and_status(self):
        current, prior, closure, held = c.snapshots()
        self.assertEqual(current.keys(), self.spells.keys())
        proof = json.loads(
            c.verified(c.HERE.parent / "occurrences/receipt.json", c.OCCURRENCES)
        )
        self.assertEqual(
            set(proof["new"]), {"spell_wall_of_fire", "spell_wall_of_thorns"}
        )
        self.assertEqual(
            proof["held"],
            {
                "spell_weird": {
                    "semantic_lifting.action_links": "incomplete sense policy"
                }
            },
        )
        areas = json.loads(
            c.verified(c.HERE.parent / "area_composition/receipt.json", c.AREA_TRANSFER)
        )
        clouds = json.loads(
            c.verified(c.HERE.parent / "clouds/transfer-receipt.json", c.CLOUD_TRANSFER)
        )
        control = json.loads(
            c.verified(c.HERE.parent / "clouds/control-receipt.json", c.CLOUD_CONTROL)
        )
        self.assertTrue(control["new"].items() <= clouds["new"].items())
        promoted = proof["new"] | areas["new"] | clouds["new"] | self.qualified
        self.assertEqual(held - promoted.keys(), self.held.keys())
        for k, row in promoted.items():
            if not current[k]["casting_modes"]:
                self.assertEqual(k, "spell_arcanists_magic_aura")
                self.assertTrue(current[k]["timing_stop"])
                self.assertEqual(self.spells[k]["unresolved_references"], "0")
                self.assertEqual(self.spells[k]["pdf_pages"], "110|111")
                current[k].update(casting_modes="action", timing_stop="")
            current[k].update(
                status="constructed",
                stop="",
                reader="subscriptions" if k in self.qualified else "areas",
                program_sha256=row["program"],
                trace_sha256=row["trace"],
            )
            self.assertFalse(any(self.spells[k][f] for f in c.REVIEW))
        current["spell_weird"]["stop"] = "incomplete sense policy"
        for k, v in self.spells.items():
            for f in (
                "status",
                "program_sha256",
                "trace_sha256",
                "stop",
                "casting_modes",
                "timing_stop",
                "reader",
            ):
                self.assertEqual(current[k][f], v[f], (k, f))
            if k in self.held:
                self.assertTrue(all(v[f].strip() for f in c.REVIEW))
            if k in held:
                self.assertEqual(v["earlier_review"], closure[k]["review"])
                self.assertEqual(v["prior_obligation"], current[k]["remaining"])
                for f in ("entry_stop", "full_stop", "clock_after", "capacity_after"):
                    self.assertEqual(v[f], prior[k][f])
        self.assertEqual(
            sum(bool(v["casting_modes"]) for v in self.held.values()),
            sum(bool(current[k]["casting_modes"]) for k in self.held),
        )

    def test_comparison_scope(self):
        detail = {k for k, v in self.spells.items() if v["area_detail"]}
        self.assertEqual(
            detail,
            {
                "spell_" + x
                for x in (
                    "web",
                    "darkness",
                    "wall_of_fire",
                    "wall_of_thorns",
                    "wall_of_ice",
                    "insect_plague",
                )
            },
        )
        self.assertEqual(sum(bool(v["area_binding"]) for v in self.spells.values()), 64)
        self.assertEqual(
            sum(
                v["area_binding"] != v["area_detail"]
                for k, v in self.spells.items()
                if k in detail
            ),
            3,
        )
        self.assertFalse(
            any(v["area_detail"] and not v["area_binding"] for v in self.items.values())
        )

    def test_frozen_transfer(self):
        folder = c.HERE.parent / "occurrences"
        before, after = [
            json.loads((folder / (name + ".json")).read_text())["freeze"]
            for name in ("proof", "transfer")
        ]
        self.assertEqual({k: after[k] for k in before}, before)
        self.assertEqual(
            set(after) - before.keys(),
            {"proof17", "additional-cases.json", "more.json"},
        )
        for name in (
            "thorns.json",
            "controls.json",
            "study.py",
            "overlay.py",
            "more.json",
            "additional-cases.json",
        ):
            c.verified(folder / name, after[name])
        receipt = json.loads(c.verified(folder / "receipt.json", c.OCCURRENCES))
        self.assertEqual(
            (receipt["roots"], receipt["programs"], receipt["negative_graph"]),
            (339, 78, 62),
        )
        for name in ("controls.json", "additional-cases.json"):
            for key, suite in json.loads((folder / name).read_text()).items():
                if key in receipt["held"]:
                    self.assertTrue(suite["obligations"])
                    self.assertFalse(self.spells[key]["program_sha256"])
                    continue
                row = receipt["new"][key]
                self.assertEqual(len(suite["cases"]), row["relabeled"])
                self.assertEqual(
                    sum(bool(x.get("expect")) for x in suite["cases"]), row["accepted"]
                )
                self.assertEqual(row["relabeled"], row["accepted"] + row["refused"])

    def test_reject_drift(self):
        plan = json.loads((c.HERE / "plan.json").read_text())
        self.assertEqual(plan["freeze"]["transfer17.gold"], c.GOLD)
        for name in ["study.py", "claims.json"]:
            c.verified(c.HERE / name, plan["freeze"][name])
        with self.assertRaisesRegex(ValueError, "drift"):
            c.verified(c.CATALOG, c.REPORT)

    def test_active_references(self):
        path = c.ROOT.parents[2] / "Docs/Roadmaps/ROADMAP-SRD-Rules-Ingestion.md"
        body = path.read_text()
        self.assertIn("srd_effects/catalog.csv", body)
        self.assertNotIn("spell_coverage/results/", body)

    def test_area_replay(self):
        folder = c.HERE.parent / "area_composition"
        control, transfer = [
            json.loads((folder / (name + "-plan.json")).read_bytes())["freeze"]
            for name in ("control", "transfer")
        ]
        self.assertEqual({k: transfer[k] for k in control}, control)
        self.assertEqual(set(transfer) - control.keys(), {"transfer", "parent"})
        for pin, name in {
            "control": "control.json",
            "runner": "study.py",
            "observations": "control-cases.json",
            "transfer": "transfer.json",
            "parent": "control-receipt.json",
        }.items():
            c.verified(folder / name, transfer[pin])
        before = json.loads(c.verified(folder / "control-receipt.json", c.AREA_CONTROL))
        after = json.loads(c.verified(folder / "receipt.json", c.AREA_TRANSFER))
        self.assertEqual(before["new"], after["new"])
        self.assertEqual(set(after["new"]), {"spell_insect_plague"})
        self.assertEqual(
            (
                after["roots"],
                after["records"],
                after["prior_cases"],
                after["mutations"],
            ),
            (339, 79, 164, 221),
        )
        self.assertEqual(len(set(after["transferred"])), 12)
        self.assertTrue(
            all(self.spells[k]["status"] == "constructed" for k in after["transferred"])
        )
        for k, suite in json.loads(
            (folder / "control-cases.json").read_bytes()
        ).items():
            result = after["new"][k]
            self.assertEqual(
                (result["accepted"], result["refused"], result["relabeled"]),
                (10, 21, 31),
            )
            self.assertEqual(len(suite["cases"]), result["relabeled"])
            self.assertEqual(
                sum(bool(x.get("expect")) for x in suite["cases"]), result["accepted"]
            )

    def test_frozen_assertion_scope(self):
        from evals.semantic_lifting.srd_effects.composition.held.overlay import (
            proposals,
            fact,
        )

        historical = proposals()
        tested = {k: v for k, v in self.spells.items() if v["tested_assertion"]}
        self.assertEqual(len(tested), 260)
        self.assertEqual(
            tested.keys() - self.held.keys() - self.qualified.keys(),
            {"spell_insect_plague", "spell_incendiary_cloud", "spell_cloudkill"},
        )
        baseline = c.snapshots()[0]
        self.assertTrue(
            all(
                not any(v[f] for f in c.TRIAL_FIELDS)
                for key, v in self.items.items()
                if key not in tested
            )
        )
        changes = set()
        for k, v in tested.items():
            field, _ = fact(historical[k]["fact"])
            kind = (
                "semantics" if field in ("on_failure", "repeat_damage") else "mechanics"
            )
            self.assertEqual(
                v["tested_assertion"], ".".join([historical[k]["owner"], kind, field])
            )
            self.assertTrue(v["without_assertion_stop"])
            reference = v if k in self.held else baseline[k]
            if v["without_assertion_stop"] != " / ".join(
                [reference["reader"], reference["stop"]]
            ):
                changes.add(v["name"])
        self.assertEqual(
            changes,
            {
                "Compulsion",
                "Contagion",
                "Dominate Beast",
                "Dominate Monster",
                "Dominate Person",
                "Web",
                "Revivify",
                "Rope Trick",
                "Silent Image",
                "Stone Shape",
                "Transport via Plants",
                "Starry Wisp",
            },
        )
        self.assertEqual(
            Counter(v["occurrence_screen"] for v in tested.values()),
            {
                "other or additional roles": 203,
                "single owner": 6,
                "origin or root fields": 25,
                "additional owner fields": 26,
            },
        )

    def test_stops_remain_independent(self):
        def observed(field):
            return {v["name"]: v[field] for v in self.spells.values() if v[field]}

        self.assertEqual(observed("single_area_stop"), {"Insect Plague": "extent"})
        self.assertEqual(
            observed("subscription_stop"),
            {
                "Insect Plague": "wall",
                "Cloudkill": "range",
                "Incendiary Cloud": "wall",
                "Wind Wall": "unknown occurrence",
                "Web": "geometry",
                "Wall of Ice": "unknown occurrence",
            },
        )
        self.assertEqual(
            observed("alias_stop"),
            {"Insect Plague": "obscurement", "Cloudkill": "wall"},
        )
        primary = self.spells["spell_insect_plague"]
        self.assertEqual(
            [primary[k] for k in ("stop", "area_detail")],
            ["", "role"],
        )
        with self.assertRaisesRegex(ValueError, "study coverage"):
            c.trials({}, dict(arms={}, cohort=[]), {})

    def test_native_area_inventory_and_movement(self):
        tested = {k: v for k, v in self.spells.items() if v["area_inventory_stop"]}
        self.assertEqual(len(tested), 259)
        self.assertEqual(
            tested.keys() - self.held.keys() - self.qualified.keys(),
            {"spell_incendiary_cloud", "spell_cloudkill"},
        )
        folder = c.HERE.parent / "area_composition/transfer"
        pins = json.loads((folder / "motion-plan.json").read_bytes())["freeze"]
        self.assertEqual(c.HELD259, pins["trial"])
        self.assertEqual(c.AREA_TRANSFER, pins["area_report"])
        self.assertEqual(
            {k for k, v in self.items.items() if any(v[f] for f in c.AREA_DIAGNOSTICS)},
            tested.keys(),
        )
        counts = Counter(v["area_inventory_stop"] for v in tested.values())
        self.assertNotIn("", counts)
        self.assertEqual(
            counts.most_common(3),
            [("origin", 88), ("area duration", 61), ("area roles", 47)],
        )
        clouds = {"spell_incendiary_cloud", "spell_cloudkill"}
        detailed = clouds | {
            "spell_wall_of_ice",
            "spell_wind_wall",
            "spell_moonbeam",
            "spell_web",
        }
        for field in ("area_components", "area_reconstruction_stop"):
            self.assertEqual({k for k, v in tested.items() if v[field]}, detailed)
        for field in ("motion_fields_stop", "crossing_stop", "stationary_replay"):
            self.assertEqual({k for k, v in tested.items() if v[field]}, clouds)
        for k in clouds:
            row = tested[k]
            self.assertEqual(row["area_reconstruction_stop"], "unknown occurrence")
            self.assertIn("direction", row["motion_fields_stop"])
            self.assertEqual(row["crossing_stop"], "event binding")
            self.assertEqual(
                row["stationary_replay"], "diagnostic only, 7 settled, 11 refused"
            )
            self.assertTrue(row["trace_sha256"] and row["program_sha256"])
            self.assertEqual(row["basis"], "offline moving area replay")
        self.assertIn("check_modifier", tested["spell_web"]["area_components"])
        self.assertEqual(tested["spell_moonbeam"]["area_components"], "cylinder")
