import CzTax.Proofs
import RuleChanges.Recalculation

/-! Spolecny zaklad nastroju, ktere zkouseji model se zmenenym pravidlem: zmena hodnoty nebo jednoho mista ve vypoctu,
kopie zavislych definic, prehrani dukazu v jadre a zkouska vyroku vet na vzorcich. Model na disku se nemeni, kopie vznikaji
jen v pameti. Knihovna neni soucasti bezneho sestaveni, pouzivaji ji soubory `tools/*.lean`. -/

namespace RuleChanges
open Lean Meta

/-! ## Vzorky vstupu -/

abbrev Gen := StateM StdGen

def Gen.nat (low high : Nat) : Gen Nat := fun g => randNat g low high
def Gen.pick (fallback : Gen α) (options : List (Gen α)) : Gen α := do
  (options[← Gen.nat 0 (options.length - 1)]?).getD fallback
def Gen.ap (f : Gen (α → β)) (x : Gen α) : Gen β := do return (← f) (← x)
def Gen.whole : Gen (Nat → Int) := return Int.ofNat

/-- Soused hranice, nebo hodnota v sirsim okoli. Po zmene sazby se hranice posune i o tisice korun. -/
def Gen.near (x : Int) : Gen Int := do
  let spread ← Gen.pick (pure 1) [pure 1, pure 1, pure 1000, pure 20000]
  return x + (← Gen.nat 0 (2 * spread) : Nat) - spread

/-- Nula, mala cisla, hodnoty z pravidel i se sousedy, okoli cisel z vyroku `near` a nahodne castky ruznych radu. -/
def Gen.int (pool near : List Int) : Gen Int := do
  match ← Gen.nat 0 11 with
  | 0 | 1 | 2 => return 0
  | 3 | 4 => return (← Gen.nat 0 8 : Nat) - 3
  | 5 | 6 | 7 => return pool[← Gen.nat 0 (pool.length - 1)]?.getD 1 + (← Gen.nat 0 2 : Nat) - 1
  | 8 => match near[← Gen.nat 0 (near.length - 1)]? with
    | some x => Gen.near x
    | none => return (← Gen.nat 0 1000 : Nat)
  | 9 => return -(← Gen.nat 0 100000 : Nat)
  | 10 => return (← Gen.nat 0 200000 : Nat)
  | _ => return (← Gen.nat 0 10000000 : Nat)
/-- Prirozena cisla jsou v modelu pocty let, mesicu a dnu. Velka by jen zahltila rekurzi. -/
def Gen.natural (pool : List Nat) : Gen Nat := do
  match ← Gen.nat 0 7 with
  | 0 | 1 => Gen.nat 0 3
  | 2 | 3 | 4 => return pool[← Gen.nat 0 (pool.length - 1)]?.getD 1 + (← Gen.nat 0 2) - 1
  | 5 | 6 => Gen.nat 0 40
  | _ => Gen.nat 0 400
/-- Roky kolem obdobi modelu. Nahodne cislo by se do ucinnosti zakona netrefilo. -/
def Gen.year : Gen Nat := Gen.nat 2019 2028
def Gen.rat (pool near : List Int) : Gen Rat := do
  let n ← Gen.int pool near
  let d ← Gen.nat 1 12
  return if (← Gen.nat 0 2) == 0 then n / (d : Rat) else n
/-- Mzdy v predpokladu roku jsou prirozena cisla, ale v radu castek. -/
def Gen.assumption (pool near : List Int) : Gen CzLaw.Zdp.Dpfo.Assumption := do
  let amount : Gen Nat := return (← Gen.int pool near).toNat
  return ⟨← Gen.year, ← amount, ← amount, ← amount⟩
def Gen.fin (last : Nat) : Gen (Fin (last + 1)) := do return Fin.ofNat (last + 1) (← Gen.nat 0 last)
/-- Dny let 2019 az 2028. -/
def Gen.date : Gen Std.Time.PlainDate := do
  let days ← Gen.nat 0 3652
  return (CzLaw.DanovyRad.Deadlines.dayOf 2019 1 1).addDays (.ofNat days)
def Gen.text : Gen String := do return ["", "a", "b"][← Gen.nat 0 2]?.getD ""
def Gen.subtype {p : α → Prop} [DecidablePred p] (fallback : { x // p x }) (x : Gen α) : Gen { x // p x } := do
  let value ← x
  return if h : p value then ⟨value, h⟩ else fallback
def Gen.list (x : Gen α) : Gen (List α) := do (List.range (← Gen.nat 0 5)).mapM fun _ => x
/-- Prvky seznamu z pravidel maji prednost pred nahodnou hodnotou tehoz typu. -/
def Gen.member (xs : List α) (x : Gen α) : Gen α := do
  match xs[← Gen.nat 0 (xs.length - 1)]? with
  | some known => if (← Gen.nat 0 19) == 0 then x else return known
  | none => x

/-- Funkci na vstupu vety zastoupi konstanta. -/
def Gen.constant (α : Type) (x : Gen β) : Gen (α → β) := do
  let y ← x
  return fun _ => y
/-- Stav, ktery od nahodneho dne trva. -/
def Gen.since : Gen (Std.Time.PlainDate → Bool) := do
  let start ← Gen.date
  return fun d => decide (start.toEpochDay.val ≤ d.toEpochDay.val)

/-- Zkouska pro vsechny prvky seznamu. Predpoklad `x ∈ seznam` by nahodna hodnota nesplnila. -/
def each (xs : List α) (test : α → Option Bool) : Option Bool :=
  let results := xs.filterMap test
  if results.isEmpty then none else some (results.all id)

/-- Kolik vzorku splnilo predpoklady a zda nektery z nich tvrzeni porusil. Vzorky bez splnenych predpokladu
jsou levne, proto jich smi byt mnohem vic. -/
def search (samples : Nat) (test : Gen (Option Bool)) : Nat × Bool := Id.run do
  let mut g := mkStdGen 2026
  let mut used := 0
  for _ in [0:samples * 40] do
    let (result, next) := test.run g
    g := next
    match result with
    | none => pure ()
    | some true => used := used + 1
    | some false => return (used + 1, true)
    if used ≥ samples then break
  return (used, false)

/-- Deklarace nekterych knihoven modelu, ne Leanu. -/
def ours (env : Environment) (n : Name) : Bool :=
  match env.getModuleIdxFor? n with
  | some i => (`RuleChanges.Recalculation :: CzTax.Proofs.libraries).any (·.isPrefixOf env.header.moduleNames[i.toNat]!)
  | none => false

structure Context where
  /-- Ciselne konstanty pravidel. U nich se rozhoduje o hranicich. -/
  pool : Expr
  /-- Castky zapsane ve vyroku zkousene vety a v jeho pomocnych definicich. -/
  near : Expr := toExpr ([] : List Int)
  /-- Mala cisla zapsana ve vypoctu. -/
  small : Expr
  /-- Seznamy z pravidel podle typu prvku. -/
  lists : List (Expr × Name)

partial def genFor (ctx : Context) (type : Expr) : MetaM Expr := do
  let type ← whnfR type
  let base ← do
    if type.isConstOf ``Int then return ← mkAppM ``Gen.int #[ctx.pool, ctx.near]
    if type.isConstOf ``Nat then return ← mkAppM ``Gen.natural #[ctx.small]
    if type.isConstOf ``Rat then return ← mkAppM ``Gen.rat #[ctx.pool, ctx.near]
    if type.isConstOf ``CzLaw.Zdp.Dpfo.Assumption then return ← mkAppM ``Gen.assumption #[ctx.pool, ctx.near]
    if type.isConstOf ``Std.Time.PlainDate then return mkConst ``Gen.date
    if type.isConstOf ``String then return mkConst ``Gen.text
    if type.isAppOfArity ``Subtype 2 then
      let one ← mkNumeral type.appFn!.appArg! 1
      let valid ← mkDecideProof (type.appArg!.beta #[one])
      let fallback ← mkAppOptM ``Subtype.mk #[none, type.appArg!, one, valid]
      return ← mkAppM ``Gen.subtype #[fallback, ← genFor ctx type.appFn!.appArg!]
    if type.isAppOfArity ``Fin 1 then
      let some (n + 1) ← getNatValue? (← whnf type.appArg!) | throwError "neumim vzorek typu {type}"
      return ← mkExpectedTypeHint (mkApp (mkConst ``Gen.fin) (mkNatLit n)) (← mkAppM ``Gen #[type])
    if let .forallE _ d b _ := type then
      if b.hasLooseBVars then throwError "neumim vzorek typu {type}"
      let constant ← mkAppM ``Gen.constant #[d, ← genFor ctx b]
      if d.isConstOf ``Std.Time.PlainDate && b.isConstOf ``Bool then
        return ← mkAppM ``Gen.pick #[constant, ← mkListLit (← inferType constant) [constant, mkConst ``Gen.since]]
      return constant
    if type.isAppOfArity ``List 1 then mkAppM ``Gen.list #[← genFor ctx type.appArg!]
    else
      let .const n us := type.getAppFn | throwError "neumim vzorek typu {type}"
      let some (.inductInfo ind) := (← getEnv).find? n | throwError "neumim vzorek typu {type}"
      if ind.isRec || ind.numIndices > 0 then throwError "neumim vzorek typu {type}"
      let options ← ind.ctors.mapM fun ctor => do
        let mut e ← mkAppOptM ``Pure.pure #[mkConst ``Gen, none, none, mkAppN (mkConst ctor us) type.getAppArgs]
        repeat
          let t ← whnf (← inferType e).appArg!
          let .forallE _ d b _ := t | break
          if b.hasLooseBVars || (← isProp d) then throwError "neumim vzorek typu {type}"
          e ← mkAppM ``Gen.ap #[e, ← genFor ctx d]
        return e
      match options with
      | [] => throwError "neumim vzorek typu {type}"
      | [x] => pure x
      | x :: _ => mkAppM ``Gen.pick #[x, ← mkListLit (← inferType x) options]
  for (t, n) in ctx.lists do
    if t == type then return ← mkAppM ``Gen.member #[mkConst n, base]
  return base

/-- Implicitni argumenty vety jsou pro vzorky obycejne. Vychozi hodnota argumentu do jeho typu nepatri. -/
def explicit : Expr → Expr
  | .lam n d b _ => .lam n d.consumeTypeAnnotations (explicit b) .default
  | e => e

def sampled (ctx : Context) (test : Expr) (xs : Array Expr) : MetaM (Nat → Expr) := do
  let mut e ← mkAppOptM ``Pure.pure #[mkConst ``Gen, none, none, explicit (← mkLambdaFVars xs test)]
  for x in xs do
    let type ← whnfR (← inferType x)
    let mut value ← genFor ctx type
    if (← x.fvarId!.getUserName) == `year && (type.isConstOf ``Nat || type.isConstOf ``Int) then
      let years ← if type.isConstOf ``Nat then pure (mkConst ``Gen.year) else mkAppM ``Gen.ap #[mkConst ``Gen.whole, mkConst ``Gen.year]
      value ← mkAppM ``Gen.pick #[years, ← mkListLit (← inferType value) [years, years, years, value]]
    e ← mkAppM ``Gen.ap #[e, value]
  let search := (← mkAppM ``search #[toExpr 1, e]).appFn!.appFn!
  return fun samples => mkApp2 search (toExpr (if xs.isEmpty then 1 else samples)) e

/-- Predpoklad `x.pole = hodnota` rovnou dosadi do vzorku, jinak by ho nahodna karta splnila zridka. -/
def solve (body : Expr) (data : Array Expr) (hyp : Expr) : MetaM Expr := do
  let some (_, left, value) := hyp.eq? | return body
  let .const field _ := left.getAppFn | return body
  let some info ← getProjectionFnInfo? field | return body
  let x := left.appArg!
  if info.fromClass || !data.contains x || (value.find? (· == left)).isSome then return body
  let .const type us := (← whnfR (← inferType x)).getAppFn | return body
  let fields ← (getStructureFields (← getEnv) type).mapM fun f => do
    let old ← mkProjection x f
    return if ← isDefEq old left then value else old
  return body.replaceFVar x (mkAppN (mkConst info.ctorName us) ((← whnfR (← inferType x)).getAppArgs ++ fields))

/-- Rozhodnutelna shoda dvou hodnot i u struktur bez vlastni instance. -/
partial def same (type a b : Expr) : MetaM Expr := do
  let type ← whnfR type
  if let some inst ← synthInstance? (← mkAppM ``DecidableEq #[type]) then
    return mkApp2 (mkConst ``Decidable.decide) (← mkEq a b) (mkApp2 inst a b)
  if type.isAppOfArity ``List 1 then
    let t := type.appArg!
    let eq ← withLocalDeclD `x t fun x => withLocalDeclD `y t fun y => do mkLambdaFVars #[x, y] (← same t x y)
    return ← mkAppM ``List.isEqv #[a, b, eq]
  let .const n _ := type.getAppFn | throwError "neumim porovnat {type}"
  let some info := getStructureInfo? (← getEnv) n | throwError "neumim porovnat {type}"
  let mut result := mkConst ``true
  for field in info.fieldNames.reverse do
    let x ← mkProjection a field
    result ← mkAppM ``and #[← same (← inferType x) x (← mkProjection b field), result]
  return result

/-- Rozbali definici nebo strukturu, ktera vyrok jen pojmenovava, napr. `p.Enacted` na `p.assumed = none`. -/
def expose (p : Expr) : MetaM (Option Expr) := do
  let .const n _ := p.getAppFn | return none
  unless ours (← getEnv) n do return none
  if let some info := getStructureInfo? (← getEnv) n then
    return ← withLocalDeclD `h p fun h => do
      let types ← info.fieldNames.toList.mapM fun f => do inferType (← mkProjection h f)
      if types.any (·.containsFVar h.fvarId!) then return none
      match types.reverse with
      | [] => return none
      | last :: rest => return some (← rest.foldlM (fun acc t => mkAppM ``And #[t, acc]) last)
  unfoldDefinition? p

/-- Rozhodnuti vyroku jako hodnota `Bool`. -/
partial def verdict (p : Expr) : MetaM Expr := do
  let p ← zetaReduce p.consumeMData
  if let some inst ← synthInstance? (mkApp (mkConst ``Decidable) p) then
    return mkApp2 (mkConst ``Decidable.decide) p inst
  if let .forallE _ d b _ := p then
    if !b.hasLooseBVars && (← isProp d) then return ← mkAppM ``or #[← mkAppM ``not #[← verdict d], ← verdict b]
  if let some m ← matchMatcherApp? p then
    let motive ← lambdaTelescope m.motive fun xs _ => mkLambdaFVars xs (mkConst ``Bool)
    let alts ← m.alts.mapM fun alt => lambdaTelescope alt fun xs body => do mkLambdaFVars xs (← verdict body)
    return { m with motive, alts }.toExpr
  match p.getAppFnArgs with
  | (``And, #[a, b]) => mkAppM ``and #[← verdict a, ← verdict b]
  | (``Eq, #[type, a, b]) => same type a b
  | (``Membership.mem, #[type, .app (.const ``List _) _, _, xs, x]) =>
    mkAppM ``List.any #[xs, ← withLocalDeclD `y type fun y => do mkLambdaFVars #[y] (← same type x y)]
  | _ =>
    let some inner ← expose p | throwError "neumim rozhodnout {p}"
    verdict inner

/-- Typovy parametr na zacatku vety zastoupi prirozena cisla. -/
partial def concrete (type : Expr) : MetaM Expr := do
  let .forallE _ d b info := type | return type
  if d matches .sort (.succ _) then return ← concrete (b.instantiate1 (mkConst ``Nat))
  if info.isInstImplicit && !(← isProp d) then return ← concrete (b.instantiate1 (← synthInstance d))
  return type

/-- Hodnoty, pro ktere ma platit cast zaveru, budou vzorky jako parametry vety: `∀ x, P x ∧ Q` misto `(∀ x, P x) ∧ Q`. -/
partial def pull (p : Expr) (k : Array Expr → Expr → MetaM α) : MetaM α := do
  let p ← zetaReduce p.consumeMData
  if (← synthInstance? (mkApp (mkConst ``Decidable) p)).isSome then return ← k #[] p
  if let .forallE n d b _ := p then
    unless ← isProp d do return ← withLocalDeclD n d fun x => pull (b.instantiate1 x) fun xs q => k (#[x] ++ xs) q
    if b.hasLooseBVars then return ← k #[] p
    return ← pull b fun xs q => k xs (.forallE n d q .default)
  match p.getAppFnArgs with
  | (``And, #[a, b]) => pull a fun xs a => pull b fun ys b => k (xs ++ ys) (mkAnd a b)
  | _ => k #[] p

/-- Zkouska vyroku vety na vzorcich. Predpoklady vyradi vzorek, zaver rozhoduje. -/
def checker (ctx : Context) (type : Expr) : MetaM (Nat → Expr) := do
  forallTelescope (← zetaReduce (← concrete type)) fun xs goal => pull goal fun ys goal => do
    let xs := xs ++ ys
    let mut data := #[]
    let mut hyps := #[]
    for x in xs do
      if ← isProof x then
        let h ← inferType x
        hyps := hyps.push ((← expose h).getD h)
      else data := data.push x
    let mut body ← mkAppM ``Option.some #[← verdict goal]
    let mut members := []
    for h in hyps.reverse do
      if let (``Membership.mem, #[_, .app (.const ``List _) _, _, list, x]) := h.getAppFnArgs then
        if data.contains x && !list.containsFVar x.fvarId! then
          members := (x, list) :: members
          continue
      body ← mkAppM ``cond #[← verdict h, body, ← mkAppOptM ``Option.none #[mkConst ``Bool]]
    for (x, list) in members.reverse do
      body ← mkAppM ``each #[list, ← mkLambdaFVars #[x] body]
      data := data.erase x
    for h in hyps do body ← solve body data h
    sampled ctx body data

/-- Lisi se zmenena definice od puvodni na nekterem vzorku? -/
def comparison (ctx : Context) (name : Name) (type changed : Expr) : MetaM (Nat → Expr) :=
  forallTelescope type fun xs result => do
    sampled ctx (← mkAppM ``Option.some #[← same result (mkAppN (mkConst name) xs) (mkAppN changed xs)]) xs

/-! ## Zmeny jednoho mista -/

def strictness : List (Name × Name) :=
  [(``LE.le, ``LT.lt), (``LT.lt, ``LE.le), (``GE.ge, ``GT.gt), (``GT.gt, ``GE.ge)]
/-- Zamena funkce, pocet vsech argumentu a z nich poslednich explicitnich. Funkci predanou bez argumentu nemenime. -/
def exchanges : List (Name × Name × Nat × Nat) :=
  [(``Min.min, ``Max.max, 4, 2), (``Max.max, ``Min.min, 4, 2), (``HAdd.hAdd, ``HSub.hSub, 6, 2), (``HSub.hSub, ``HAdd.hAdd, 6, 2),
   (``and, ``or, 2, 2), (``or, ``and, 2, 2), (``And, ``Or, 2, 2), (``Or, ``And, 2, 2),
   (``Rat.ceil, ``Rat.floor, 1, 1), (``Rat.floor, ``Rat.ceil, 1, 1)]

def candidates (e : Expr) : MetaM (List Expr) := do
  let .const f _ := e.getAppFn | return []
  let args := e.getAppArgs
  if let some to := strictness.lookup f then
    if args.size == 4 then return [← mkAppM to #[args[2]!, args[3]!]]
  if let some (to, size, explicit) := exchanges.lookup f then
    if args.size == size then return [← mkAppM to (args.extract (size - explicit) size)]
  match f, args with
  | ``not, #[b] => return [b]
  | ``CzLaw.pos, #[x] => return [x]
  | ``ite, #[_, _, _, t, e] | ``cond, #[_, _, t, e] => return [t, e]
  | ``OfNat.ofNat, #[type, .lit (.natVal n), _] =>
    let lit (n : Nat) := mkAppOptM ``OfNat.ofNat #[type, mkRawNatLit n, none]
    (if n > 0 then [n + 1, n - 1] else [n + 1]).mapM lit
  | ``OfScientific.ofScientific, #[type, inst, m, s, x] =>
    let some n := (← getNatValue? m) <|> m.rawNatLit? | return []
    return [n + 1, n - 1].map fun n => mkAppN e.getAppFn #[type, inst, mkRawNatLit n, s, x]
  | _, _ => return []

structure Change where
  before : String
  after : String
  value : Expr

/-- Poradi argumentu konstruktoru, ktere jen opakuji vychozi hodnotu pole. Zapis pravidla je neuvadi. -/
def unwritten (f : Expr) (args : Array Expr) : MetaM (List Nat) := do
  let .const ctor us := f | return []
  let env ← getEnv
  let some (.ctorInfo info) := env.find? ctor | return []
  let some type := getStructureInfo? env info.induct | return []
  unless args.size == info.numParams + info.numFields do return []
  let value (field : Name) := (type.fieldNames.idxOf? field).bind fun i => args[info.numParams + i]?
  type.fieldNames.toList.zipIdx.filterMapM fun (field, i) => do
    let some fn := getEffectiveDefaultFnForField? env info.induct field | return none
    let some (_, default) ← instantiateStructDefaultValueFn? fn (some us) (args.extract 0 info.numParams) (return value ·) | return none
    return if value field == some default then some (info.numParams + i) else none

/-- Vsechny zmeny jednoho mista ve vypoctu. Typy, dukazy a instance zustavaji, rozhodnutelnost podminky se odvodi znovu. -/
partial def changes (e : Expr) : MetaM (List Change) := do
  let text (e : Expr) : MetaM String := do
    return (toString (← ppExpr e)).replace "\n" " "
  let own ← (← candidates e).mapM fun c => return Change.mk (← text e) (← text c) c
  let inner ← match e with
    | .lam n d b i => withLocalDecl n i d fun x => do
      (← changes (b.instantiate1 x)).mapM fun c => return { c with value := ← mkLambdaFVars #[x] c.value }
    | .letE n t v b _ =>
      let first := (← changes v).map fun c => { c with value := e.updateLetE! t c.value b }
      let rest ← withLetDecl n t v fun x => do
        (← changes (b.instantiate1 x)).mapM fun c => return { c with value := ← mkLetFVars #[x] c.value (usedLetOnly := false) }
      pure (first ++ rest)
    | .mdata m b => return (← changes b).map fun c => { c with value := .mdata m c.value }
    | .proj s i b => return (← changes b).map fun c => { c with value := .proj s i c.value }
    | .app .. =>
      let f := e.getAppFn
      let args := e.getAppArgs
      if f.isConstOf ``OfNat.ofNat || f.isConstOf ``OfScientific.ofScientific then pure [] else
      let infos := (← getFunInfoNArgs f args.size).paramInfo
      let decidable := f.isConstOf ``ite || f.isConstOf ``dite || f.isConstOf ``Decidable.decide
      let at_ := if f.isConstOf ``Decidable.decide then 0 else 1
      let default ← unwritten f args
      let mut out := []
      for i in [0:args.size] do
        if default.contains i then continue
        let condition := decidable && i == at_
        let some a := args[i]? | continue
        unless condition || (infos[i]?.map (·.isExplicit)).getD true do continue
        if ← isProof a then continue
        unless condition do
          if ← forallTelescopeReducing (← inferType a) fun _ t => return t.isSort then continue
        let number := a.isAppOf ``OfNat.ofNat || a.isAppOf ``OfScientific.ofScientific
        for c in ← changes a do
          let mut args := args.set! i c.value
          if condition then
            let some inst ← synthInstance? (mkApp (mkConst ``Decidable) c.value) | continue
            args := args.set! (i + 1) inst
          let value := mkAppN f args
          -- Samotne cislo by v popisu nic nereklo.
          let change ← if number then pure (Change.mk (← text e) (← text value) value) else pure { c with value }
          out := out ++ [change]
      pure out
    | _ => pure []
  return own ++ inner

/-- Cely vysledek nahrazeny nulou nebo nepravdou. -/
def constantResult (type : Expr) : MetaM (List Change) :=
  forallTelescope type fun xs result => do
    let value? ← match ← whnfR result with
      | .const ``Int _ => pure (some (toExpr (0 : Int)))
      | .const ``Rat _ => pure (some (toExpr (0 : Rat)))
      | .const ``Nat _ => pure (some (toExpr 0))
      | .const ``Bool _ => pure (some (toExpr false))
      | _ => pure none
    let some value := value? | return []
    return [⟨"cely vysledek", toString (← ppExpr value), ← mkLambdaFVars xs value⟩]

/-! ## Kopie zavislych deklaraci -/

abbrev Names := Std.HashMap Name Name

def rename (m : Names) (e : Expr) : Expr := e.replace fun e => do
  let .const c u := e | none
  let d ← m[c]?
  guard (c != d)
  return .const d u

/-- Telo pro spusteni. U rekurze ho cteme z rozvinovaci rovnice, protoze rekurzor nelze prelozit. -/
def runnable (n : Name) (d : DefinitionVal) : MetaM Expr := do
  let some eq ← getUnfoldEqnFor? n | return d.value
  forallTelescope (← getConstInfo eq).type fun xs t => do
    let some (_, _, rhs) := t.eq? | return d.value
    mkLambdaFVars xs rhs

/-- Vsechny zmeny pravidla v pevnem poradi. Rekurzivni pravidlo menime v rozvinovaci rovnici, v ulozenem tele vypocet
prekryva rekurzor. -/
def ruleChanges (n : Name) (d : DefinitionVal) : MetaM (List Change) :=
  return (← constantResult d.type) ++ (← changes (← runnable n d))

/-- Zmenene pravidlo pod jmenem v prostoru `space`. Zmenu rekurze lze jen spustit, dukazy nad ni jadro neprehraje. -/
def addChanged (space n : Name) (d : DefinitionVal) (value : Expr) : MetaM Name := do
  let name := space ++ n
  if value.getUsedConstants.contains n then
    let value := rename (({} : Names).insert n name) value
    addAndCompile (.mutualDefnDecl [{ d with name, value, all := [name], safety := .unsafe, hints := .opaque }])
  else addAndCompile (.defnDecl { d with name, value, all := [name] })
  return name

/-- Spustitelna kopie vsech definic zavislych na zmenene. -/
partial def runCopy (space n : Name) : StateRefT Names MetaM Unit := do
  if (← get).contains n then return
  modify (·.insert n n)
  unless ours (← getEnv) n do return
  let some (.defnInfo d) := (← getEnv).find? n | return
  if ← isProp d.type then return
  let value ← runnable n d
  let used := value.getUsedConstants
  for dep in used do unless dep == n do runCopy space dep
  let m ← get
  unless used.any (fun c => m.getD c c != c) do return
  let name := space ++ n
  let value := rename (m.insert n name) value
  let copy := { d with name, value, type := rename m d.type, all := [name], safety := .unsafe, hints := .opaque }
  addAndCompile (if used.contains n then .mutualDefnDecl [copy] else .defnDecl copy)
  modify (·.insert n name)

/-- Casovy strop pro praci jadra. Marne srovnavani zmenenych definic ho muze zamestnat bez konce a tyto kroky
se do pocitadla `maxHeartbeats` nezapocitavaji. Nejdelsi dukaz modelu overi za nekolik sekund. -/
def withDeadline (act : IO.CancelToken → MetaM α) (seconds : Nat := 20) : MetaM α := do
  let cancel ← IO.CancelToken.new
  let finished ← IO.mkRef false
  let _ ← IO.asTask (prio := .dedicated) do
    for _ in [0:10 * seconds] do
      if ← finished.get then return
      IO.sleep 100
    cancel.set
  try act cancel finally finished.set true

structure Replay where
  names : Names := {}
  failed : NameSet := {}

/-- Logicka kopie definic a dukazu. Dukaz, ktery jadro se zmenenou definici odmitne, zustane mezi neuspesnymi. -/
partial def replay (cancel : IO.CancelToken) (space n : Name) : StateRefT Replay CoreM Unit := do
  if (← get).names.contains n then return
  modify fun s => { s with names := s.names.insert n n }
  unless ours (← getEnv) n do return
  let some ci := (← getEnv).find? n | return
  let some value := ci.value? (allowOpaque := true) | return
  let used := ci.type.getUsedConstants ++ value.getUsedConstants
  for dep in used do replay cancel space dep
  let s ← get
  if used.any s.failed.contains then
    modify fun s => { s with failed := s.failed.insert n }
    return
  unless used.any (fun c => s.names.getD c c != c) do return
  let name := space ++ n
  let type := rename s.names ci.type
  let value := rename s.names value
  let decl := match ci with
    | .defnInfo d => Declaration.defnDecl { d with name, type, value, all := [name] }
    | _ => .thmDecl { name, levelParams := ci.levelParams, type, value, all := [name] }
  match (← getEnv).addDeclCore 0 1000 decl (some cancel) with
  | .ok env => setEnv env; modify fun s => { s with names := s.names.insert n name }
  | .error _ => modify fun s => { s with failed := s.failed.insert n }

/-- Deklarace, o ktere vyrok pres definice vypovida. -/
partial def reach (n : Name) : StateRefT NameSet CoreM Unit := do
  if (← get).contains n then return
  unless ours (← getEnv) n do return
  modify (·.insert n)
  if let some (.defnInfo d) := (← getEnv).find? n then
    for dep in d.value.getUsedConstants do reach dep

unsafe def evalSearch (space : Name) (e : Expr) : MetaM (Nat × Bool) := do
  let name := space ++ `vysledek
  addAndCompile <| .defnDecl { name, levelParams := [], type := ← inferType e, value := e, hints := .opaque, safety := .unsafe }
  evalConst (Nat × Bool) name

/-! ## Zmena hodnoty -/

private def literal (type : Expr) (num : Int) (den : Nat) : MetaM Expr := do
  if den == 0 then throwError "Nulovy jmenovatel"
  if type.isConstOf ``Rat then return toExpr ((num : Rat) / den)
  if den != 1 then throwError "Necelociselna hodnota celeho pravidla"
  if type.isConstOf ``Int then return toExpr num
  if type.isConstOf ``Nat && num ≥ 0 then return toExpr num.toNat
  throwError "Pravidlo nebere zadanou ciselnou hodnotu"

/-- Ciselne pravidlo s jinou hodnotou. Je-li hodnota podle let, zmeni se jen v danem roce. -/
def replaceValue (name : Name) (year : Nat) (type : Expr) (num : Int) (den : Nat) : MetaM Expr := do
  let .forallE _ domain _ _ := type | return ← literal type num den
  let some period ← synthInstance? (mkApp (mkConst ``CzLaw.LawPeriod) domain)
    | throwError "Ciselna funkce nema rok platnosti"
  withLocalDeclD `p domain fun p => do
    let original := mkApp (mkConst name) p
    let proposed ← literal (← inferType original) num den
    let actual := mkApp3 (mkConst ``CzLaw.LawPeriod.year) domain period p
    mkLambdaFVars #[p] (← mkAppM ``ite #[← mkEq actual (toExpr year), proposed, original])

/-- Zmenena hodnota z polozky `entry` pod jmenem v prostoru `space`. Ostatni roky ctou puvodni pravidlo. `addChanged` by
tento odkaz pokladalo za rekurzi a zmenena hodnota by v nich volala bez konce sama sebe. -/
def addValue (space n : Name) (d : DefinitionVal) (year : Nat) (entry : Json) : MetaM Name := do
  let value ← replaceValue n year d.type (← ofExcept (entry.getObjValAs? Int "citatel"))
    (← ofExcept (entry.getObjValAs? Nat "jmenovatel"))
  let name := space ++ n
  addAndCompile (.defnDecl { d with name, value, all := [name] })
  return name

/-! ## Vety a jejich zkousky -/

def message (e : Exception) : CoreM String := return (← e.toMessageData.toString).replace "\n" " "

/-- Cisla zapsana ve vypoctu, ktera vyhovi podmince. -/
def literals (wanted : Nat → Bool) (e : Expr) : StateRefT (List Nat) MetaM Unit :=
  e.forEach fun e => do
    if let .lit (.natVal n) := e then
      if wanted n && !(← get).contains n then modify (n :: ·)

/-- Ciselna konstanta nebo parametr roku. -/
def constant (type : Expr) : MetaM Bool := do
  let numeric (t : Expr) := t.isConstOf ``Int || t.isConstOf ``Rat || t.isConstOf ``Nat
  match type with
  | .forallE _ domain result _ =>
    return numeric result && (← synthInstance? (mkApp (mkConst ``CzLaw.LawPeriod) domain)).isSome
  | _ => return numeric type

structure Theorem where
  name : Name
  type : Expr
  reach : NameSet
  /-- Vyrok bez parametru rozhodne jediny vypocet, zadne vzorky nepotrebuje. -/
  closed : Bool := !type.isForall
  /-- Zkouska vyroku, nebo duvod, proc ji nelze sestavit. -/
  test : Except String (Nat → Expr) := .error ""
  /-- Doba zkousky na nezmenenem modelu v ms. Levne zkousky maji prednost. -/
  cost : Nat := 0

/-- Verejne vety modelu, jejichz vyrok stoji na nektere ze zmenenych deklaraci. -/
def statements (changed : Name → Bool) : MetaM (Array Theorem) := do
  let env ← getEnv
  let mut result := #[]
  for (name, ci) in env.constants.toList do
    let .thmInfo t := ci | continue
    unless (CzTax.Proofs.selection? env name).isSome && (← findDeclarationRanges? name).isSome do continue
    let ((), reach) ← ((t.type.getUsedConstants.forM (reach ·) : StateRefT NameSet CoreM Unit).run {})
    let type := t.type.instantiateLevelParams t.levelParams (t.levelParams.map fun _ => .zero)
    if reach.toList.any changed then result := result.push { name, type, reach }
  return result

/-- Hodnoty pro vzorky ze vsech pravidel, ktera vyhovi vyberu. -/
def context (inside : Name → Bool) : MetaM Context := do
  let env ← getEnv
  let mut lists := []
  let mut small := []
  let mut amounts := []
  for (n, ci) in env.constants.toList do
    let .defnInfo d := ci | continue
    unless inside n && CzLaw.lawRule.hasTag env n do continue
    if d.type.isAppOfArity ``List 1 then lists := (d.type.appArg!, n) :: lists
    small := (← (literals (fun n => 1 < n && n ≤ 400) d.value).run small).2
    if d.type.isConstOf ``Int then amounts := mkConst n :: amounts
  return { pool := ← mkListLit (mkConst ``Int) amounts, small := toExpr small, lists }

/-- Sestavi zkousku vety a overi ji na nezmenenem modelu. Vrati i pocet vzorku, ktere splnily predpoklady. -/
unsafe def prepare (ctx : Context) (samples : Nat) (t : Theorem) : MetaM (Theorem × Nat) := do
  let start ← IO.monoMsNow
  let mut count := 0
  let env ← getEnv
  let amounts := literals (400 < ·)
  let mut near := (← (amounts t.type).run []).2
  for n in t.reach.toList do
    -- Hodnoty pravidel uz obsahuje `pool`.
    if CzLaw.lawRule.hasTag env n then continue
    if let some (.defnInfo d) := env.find? n then near := (← (amounts d.value).run near).2
  let ctx := { ctx with near := toExpr (near.map Int.ofNat) }
  let test ← try
      let e ← checker ctx t.type
      let (used, bad) ← evalSearch (`Puvodni ++ t.name) (e samples)
      if bad then throwError "vzorek porusil dokazanou vetu"
      count := used
      pure (if used == 0 then .error "zadny vzorek nesplnil predpoklady" else .ok e)
    catch e => pure (.error (← message e))
  return ({ t with test, cost := (← IO.monoMsNow) - start }, count)

/-- Porusi veta nad zmenenymi definicemi nektery vzorek? Kopie definic se pro dalsi vety pouziji znovu. -/
unsafe def refuted (space : Name) (t : Theorem) (samples : Nat) (copies : Names) : MetaM (Bool × Names) := do
  let .ok test := t.test | return (false, copies)
  let test := test samples
  let start ← getEnv
  try
    let ((), names) ← (test.getUsedConstants.forM (runCopy (space ++ `Beh) ·) : StateRefT Names MetaM Unit).run copies
    return ((← evalSearch (space ++ t.name ++ .mkSimple s!"kolo{samples}") (rename names test)).2, names)
  catch _ => setEnv start; return (false, copies)

/-- Plati veta i nad zmenenymi definicemi? Staci puvodni dukaz, u vyroku bez parametru i vypocet v jadre. -/
def stillProved (space : Name) (t : Theorem) : StateRefT Replay MetaM Bool := do
  let start ← get
  let (proved, s) ← withDeadline fun cancel => do
    let ((), s) ← (replay cancel space t.name).run start
    unless s.failed.contains t.name do return (true, s)
    unless t.closed do return (false, s)
    try
      let type := rename s.names t.type
      let some inst ← synthInstance? (mkApp (mkConst ``Decidable) type) | return (false, s)
      let value := mkApp3 (mkConst ``of_decide_eq_true) type inst (← mkEqRefl (mkConst ``true))
      let decl := Declaration.thmDecl { name := space ++ `Vypocet ++ t.name, levelParams := [], type, value }
      return (((← getEnv).addDeclCore 0 1000 decl (some cancel)).toOption.isSome, s)
    catch _ => return (false, s)
  set s
  return proved

end RuleChanges
