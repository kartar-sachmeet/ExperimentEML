-- Compiled separately by CI so these declarations never enter the EML import graph.
def fixtureValue : Nat := 3
axiom fixtureAssumption : False

theorem fixtureIndirect : False := fixtureAssumption
theorem fixtureUnfinished : False := by sorry
theorem fixtureNative : (List.range 5).length = 5 := by native_decide

-- Neither visibility nor a generated-looking spelling exempts an authored proof.
private theorem fixturePrivate : False := fixtureAssumption
theorem Fixture.proof_1 : False := fixtureAssumption

-- The parent's proof term refers to the elaborator's auxiliary lemma.
theorem fixtureThroughHelper : 0 = 1 := by
  as_aux_lemma => sorry
