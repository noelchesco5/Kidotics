import KidoticCore

/-!
Axiom audit for Kidotics v0.1.0 core.
Every theorem below must depend only on standard Lean core axioms (`propext`, `Quot.sound`)
and never on `sorryAx`.
-/

#print axioms Kidotic.V1.t1_decomp
#print axioms Kidotic.V1.encode_injective
#print axioms Kidotic.V1.encode_surjective
#print axioms Kidotic.V1.kVal_add
#print axioms Kidotic.V1.kVal_mul
#print axioms Kidotic.V1.t2_kPrefix_collides
#print axioms Kidotic.V1.zero_obs_preserves_address
#print axioms Kidotic.V1.zero_obs_distinct_addresses

#check Kidotic.V1.t1_decomp
#check Kidotic.V1.encode_injective
#check Kidotic.V1.encode_surjective
#check Kidotic.V1.kVal_add
#check Kidotic.V1.kVal_mul
#check Kidotic.V1.t2_kPrefix_collides
#check Kidotic.V1.zero_obs_preserves_address
