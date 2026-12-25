import CzTax.Proofs

/-! Odmitnou verejne vety pokazenou definici? Nastroj zmeni v definici jedno misto a pro kazdou vetu, jejiz
vyrok na definici stoji, hleda na vzorcich protipriklad. Kdyz ho nenajde, prehraje puvodni dukaz v jadre.
Model na disku se nemeni, kopie definic vznikaji jen v pameti. Spousti ho `tools/mutate_rules.py`. -/

namespace Mutants
open Lean Meta

/-! ## Vzorky vstupu -/

abbrev Gen := StateM StdGen

def Gen.nat (low high : Nat) : Gen Nat := fun g => randNat g low high
def Gen.pick (fallback : Gen α) (options : List (Gen α)) : Gen α := do
  (options[← Gen.nat 0 (options.length - 1)]?).getD fallback
def Gen.ap (f : Gen (α → β)) (x : Gen α) : Gen β := do return (← f) (← x)

/-- Nula, mala cisla, hodnoty z definic i se sousedy a nahodne castky ruznych radu. -/
def Gen.int (pool : List Int) : Gen Int := do
  match ← Gen.nat 0 11 with
  | 0 | 1 | 2 => return 0
  | 3 | 4 => return (← Gen.nat 0 8 : Nat) - 3
  | 5 | 6 | 7 => return pool[← Gen.nat 0 (pool.length - 1)]?.getD 1 + (← Gen.nat 0 2 : Nat) - 1
  | 8 => return (← Gen.nat 0 1000 : Nat)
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
def Gen.rat (pool : List Int) : Gen Rat := do
  let n ← Gen.int pool
  let d ← Gen.nat 1 12
  return if (← Gen.nat 0 2) == 0 then n / (d : Rat) else n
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
  | some i => CzTax.Proofs.libraries.any (·.isPrefixOf env.header.moduleNames[i.toNat]!)
  | none => false

structure Context where
  /-- Ciselne konstanty pravidel. U nich se rozhoduje o hranicich. -/
  pool : Expr
  /-- Mala cisla zapsana ve vypoctu. -/
  small : Expr
  /-- Seznamy z pravidel podle typu prvku. -/
  lists : List (Expr × Name)

partial def genFor (ctx : Context) (type : Expr) : MetaM Expr := do
  let type ← whnfR type
  let base ← do
    if type.isConstOf ``Int then return ← mkAppM ``Gen.int #[ctx.pool]
    if type.isConstOf ``Nat then return ← mkAppM ``Gen.natural #[ctx.small]
    if type.isConstOf ``Rat then return ← mkAppM ``Gen.rat #[ctx.pool]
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

/-- Implicitni argumenty vety jsou pro vzorky obycejne. -/
def explicit : Expr → Expr
  | .lam n d b _ => .lam n d (explicit b) .default
  | e => e

def sampled (ctx : Context) (test : Expr) (xs : Array Expr) : MetaM (Nat → Expr) := do
  let mut e ← mkAppOptM ``Pure.pure #[mkConst ``Gen, none, none, explicit (← mkLambdaFVars xs test)]
  for x in xs do e ← mkAppM ``Gen.ap #[e, ← genFor ctx (← inferType x)]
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
  match p.getAppFnArgs with
  | (``And, #[a, b]) => mkAppM ``and #[← verdict a, ← verdict b]
  | (``Eq, #[type, a, b]) => same type a b
  | _ =>
    let some inner ← expose p | throwError "neumim rozhodnout {p}"
    verdict inner

/-- Zkouska vyroku vety na vzorcich. Predpoklady vyradi vzorek, zaver rozhoduje. -/
def checker (ctx : Context) (type : Expr) : MetaM (Nat → Expr) := do
  forallTelescope (← zetaReduce type) fun xs goal => do
    let mut data := #[]
    let mut hyps := #[]
    for x in xs do
      if ← isProof x then
        let h ← inferType x
        hyps := hyps.push ((← expose h).getD h)
      else data := data.push x
    let mut body ← mkAppM ``Option.some #[← verdict goal]
    for h in hyps.reverse do
      body ← mkAppM ``cond #[← verdict h, body, ← mkAppOptM ``Option.none #[mkConst ``Bool]]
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
      let mut out := []
      for i in [0:args.size] do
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

structure Replay where
  names : Names := {}
  failed : NameSet := {}

/-- Logicka kopie definic a dukazu. Dukaz, ktery jadro se zmenenou definici odmitne, zustane mezi neuspesnymi. -/
partial def replay (space n : Name) : StateRefT Replay CoreM Unit := do
  if (← get).names.contains n then return
  modify fun s => { s with names := s.names.insert n n }
  unless ours (← getEnv) n do return
  let some ci := (← getEnv).find? n | return
  let some value := ci.value? (allowOpaque := true) | return
  let used := ci.type.getUsedConstants ++ value.getUsedConstants
  for dep in used do replay space dep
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
  match (← getEnv).addDeclCore 0 1000 decl none with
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

/-! ## Beh -/

structure Theorem where
  name : Name
  reach : NameSet
  /-- Zkouska vyroku, nebo duvod, proc ji nelze sestavit. -/
  test : Except String (Nat → Expr)
  /-- Doba zkousky na nezmenenem modelu v ms. Levne zkousky maji prednost. -/
  cost : Nat

def message (e : Exception) : CoreM String := return (← e.toMessageData.toString).replace "\n" " "

def emit (fields : List (String × Json)) : IO Unit := do
  IO.println (Json.mkObj fields).compress
  (← IO.getStdout).flush

/-- Cisla zapsana ve vypoctu. -/
def literals (e : Expr) : StateRefT (List Nat) MetaM Unit :=
  e.forEach fun e => do
    if let .lit (.natVal n) := e then
      if n > 1 && n ≤ 400 && !(← get).contains n then modify (n :: ·)

/-- Ciselna konstanta nebo parametr roku. -/
def constant (type : Expr) : MetaM Bool := do
  let numeric (t : Expr) := t.isConstOf ``Int || t.isConstOf ``Rat || t.isConstOf ``Nat
  match type with
  | .forallE _ domain result _ =>
    return numeric result && (← synthInstance? (mkApp (mkConst ``CzLaw.LawPeriod) domain)).isSome
  | _ => return numeric type

unsafe def run (modules : List Name) (selected : List String) (part parts samples : Nat) : MetaM Unit := do
  let env ← getEnv
  let inside (n : Name) : Bool := match env.getModuleIdxFor? n with
    | some i => modules.any (·.isPrefixOf env.header.moduleNames[i.toNat]!)
    | none => false
  let mut targets := #[]
  let mut statements := #[]
  let mut lists := []
  let mut small := []
  let mut amounts := []
  for (n, ci) in env.constants.toList do
    match ci with
    | .defnInfo d =>
      unless inside n && CzLaw.lawRule.hasTag env n do continue
      -- Hodnotu ciselne konstanty hlida kontrola citaci.
      let wanted := selected.isEmpty || selected.any fun s => n.toString == s || n.toString.endsWith ("." ++ s)
      if wanted && !(← constant d.type) then targets := targets.push (n, d)
      if d.type.isAppOfArity ``List 1 then lists := (d.type.appArg!, n) :: lists
      small := (← (literals d.value).run small).2
      if d.type.isConstOf ``Int then amounts := mkConst n :: amounts
    | .thmInfo t =>
      if (CzTax.Proofs.selection? env n).isSome && (← findDeclarationRanges? n).isSome then
        let ((), r) ← ((t.type.getUsedConstants.forM (reach ·) : StateRefT NameSet CoreM Unit).run {})
        statements := statements.push (n, t.type, r)
    | _ => pure ()
  let ctx : Context := { pool := ← mkListLit (mkConst ``Int) amounts, small := toExpr small, lists }
  targets := targets.qsort fun a b => a.1.toString < b.1.toString
  statements := statements.filter fun (_, _, r) => targets.any fun (n, _) => r.contains n
  let theorems ← statements.mapM fun (name, type, reach) => do
    let start ← IO.monoMsNow
    let test ← try
        let e ← checker ctx type
        let (used, bad) ← evalSearch (`Puvodni ++ name) (e samples)
        if bad then throwError "vzorek porusil dokazanou vetu"
        if part == 0 then emit [("veta", toJson name), ("vzorku", toJson used)]
        pure (if used == 0 then .error "zadny vzorek nesplnil predpoklady" else .ok e)
      catch e => pure (.error (← message e))
    if part == 0 then
      if let .error reason := test then emit [("veta", toJson name), ("duvod", toJson reason)]
    return ({ name, reach, test, cost := (← IO.monoMsNow) - start } : Theorem)
  let theorems := theorems.qsort fun a b => a.cost < b.cost
  let mut index := 0
  for (n, d) in targets do
    for change in (← constantResult d.type) ++ (← changes d.value) do
      index := index + 1
      unless index % parts == part do continue
      setEnv env
      let space := `Zmena
      let new := space ++ n
      let report (rest : List (String × Json)) := emit <|
        [("poradi", toJson index), ("deklarace", toJson n), ("pred", toJson change.before), ("po", toJson change.after)] ++ rest
      try addAndCompile (.defnDecl { d with name := new, value := change.value, all := [new] })
      catch e => report [("nesestaveno", toJson (← message e))]; continue
      let relevant := theorems.filter (·.reach.contains n)
      let mut rejected : Option Name := none
      -- Kopie definic jsou pro vsechny vety stejne, staci je prelozit jednou.
      let mut copies := ({} : Names).insert n new
      -- Druhe kolo hleda dukladneji a dostanou se do nej jen zmeny, ktere prvni prezily.
      for round in [samples, 20 * samples] do
        for t in relevant do
          let .ok test := t.test | continue
          let test := test round
          let start ← getEnv
          let (hit, known) ← try
              let ((), names) ← (test.getUsedConstants.forM (runCopy (space ++ `Beh) ·) : StateRefT Names MetaM Unit).run copies
              pure ((← evalSearch (space ++ t.name ++ .mkSimple s!"kolo{round}") (rename names test)).2, names)
            catch _ => setEnv start; pure (false, copies)
          copies := known
          if hit then rejected := some t.name; break
        if rejected.isSome then break
      if let some name := rejected then report [("odmitla", toJson name)]; continue
      let differs ← try
          let (_, bad) ← evalSearch (space ++ `porovnani) ((← comparison ctx n d.type (mkConst new)) (20 * samples))
          pure (toJson bad)
        catch _ => pure Json.null
      let mut passed := #[]
      let mut open_ := #[]
      let mut s : Replay := { names := ({} : Names).insert n new }
      for t in relevant do
        s := (← (replay (space ++ `Dukaz) t.name).run s).2
        if s.failed.contains t.name then open_ := open_.push t.name else passed := passed.push t.name
      report [("lisiSe", differs), ("prosly", toJson passed), ("nejasne", toJson open_)]

unsafe def main : MetaM Unit := do
  let some text ← IO.getEnv "CZLAW_MUTANTS" | throwError "chybi CZLAW_MUTANTS"
  let config ← ofExcept (Json.parse text)
  let get (α : Type) [FromJson α] (key : String) : MetaM α := ofExcept (config.getObjValAs? α key)
  run ((← get (List String) "moduly").map String.toName) (← get (List String) "deklarace") (← get Nat "cast")
    (← get Nat "casti") (← get Nat "vzorku")

-- Soubezna kontrola by chybu jadra ohlasila az po skonceni, misto aby zmenu oznacila za nesestavenou.
set_option Elab.async false in
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
run_meta main

end Mutants
