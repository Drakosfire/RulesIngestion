"""Recovery occurs on a qualified boundary. Host observes activity and time."""

from notation import define


def attach(bank):
    define(
        bank,
        "rest",
        "glossary_short_rest_requirements glossary_short_rest_benefits glossary_short_rest_interrupt glossary_long_rest_requirements glossary_long_rest_interrupt glossary_long_rest_benefits glossary_exhaustion_effect glossary_dehydration elf_trance temp_hp_duration",
        "kind:short|long start:n wait:n prior:n slept:n light:n meditation:n segment:n breaks:n event:finish|rolls_initiative|casts_non_cantrip|takes_damage|hour_of_exertion|casts_cantrip|observe resume_now:b stopped:b trance:b asleep_now:b hp:n maximum:n original:n temp:n dice:0..1 spend:b die:6..12 roll:0..12 con:i reduced:score normal:score exhaustion:0..5 protected:0..5",
        """short kind=='short'
? not stopped and start>=( '#glossary_short_rest_requirements.mechanics.minimum_starting_hp' if short else '#glossary_long_rest_requirements.mechanics.minimum_starting_hp')
? short or wait>=60*'#glossary_long_rest_requirements.mechanics.minimum_wait_hours'
? hp<=maximum and maximum>0 and maximum<=original and reduced<=normal and protected<=exhaustion
? not short or (breaks==0 and event!='hour_of_exertion')
? segment<=slept+light+meditation and prior+segment==slept+light+meditation
? (breaks>0 or prior==0) and (meditation==0 or trance)
? not asleep_now or (not trance and event=='observe' and slept>0)
? die in [6,8,10,12]
interrupted event in '#glossary_short_rest_interrupt.mechanics.interruptions' if short else event in '#glossary_long_rest_interrupt.mechanics.interrupting_events'
? not resume_now or (interrupted and not short)
delay breaks*60*'#glossary_long_rest_interrupt.mechanics.extra_hours_on_resumption'
need (60*'#elf_trance.mechanics.long_rest_hours' if trance else 60*'#glossary_long_rest_requirements.mechanics.minimum_hours')+delay
enough meditation>=need if trance else (slept>=360 and light<=120 and slept+light>=need)
done event=='finish'
? not done or (segment>='#glossary_short_rest_requirements.mechanics.duration_minutes' if short else enough)
brief (short and done) or (not short and interrupted and segment>=60*'#glossary_long_rest_interrupt.mechanics.short_rest_minimum_hours')
full not short and done
? (brief and dice>0 and roll>0 and roll<=die) if spend else roll==0
gain max('#glossary_short_rest_benefits.mechanics.minimum_hp_per_die',roll+con) if spend else 0
cap original if full and '#glossary_long_rest_benefits.mechanics.restores_reduced_maximum_hp' else maximum
health cap if full else min(cap,hp+gain)
available 1 if full else (dice-1 if spend else dice)
score_after normal if full else reduced
buffer 0 if full else temp
remaining max(protected,exhaustion-'#glossary_exhaustion_effect.mechanics.levels_removed_per_long_rest') if full else exhaustion
occurrence 'finish_long_rest' if full else ('finish_short_rest' if brief else 'none')
interruptions breaks+(1 if resume_now else 0)
closed done or (interrupted and not resume_now)
total prior+segment
sleeping asleep_now and not done and not interrupted""",
        "health cap available score_after remaining buffer occurrence interruptions closed total sleeping",
    )
