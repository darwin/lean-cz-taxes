import Lean.Data.Json

/-! Zapis presnych castek a mereni sirky sloupcu. -/

namespace CzTax

open Lean

/-- Castka s mezerami po tisicich. -/
def fmt (i : Int) : String :=
  let s := toString i.natAbs
  let rec go (cs : List Char) : List Char :=
    if cs.length ≤ 3 then cs else go (cs.take (cs.length - 3)) ++ [' '] ++ cs.drop (cs.length - 3)
  (if i < 0 then "-" else "") ++ String.ofList (go s.toList)

/-- Castky s nejvyse ctyrmi desetinnymi misty zapiseme desetinne. Jiny pomer mesicu jako zlomek. -/
def fmtAmount (x : Rat) : String := Id.run do
  if x.den = 1 then return fmt x.num
  if 10000 % x.den != 0 then return s!"{fmt x.num}/{x.den}"
  let scaled := x.num.natAbs * 10000 / x.den
  let digits := (toString (10000 + scaled % 10000)).drop 1
  let fraction := digits.toString.toList.reverse.dropWhile (· == '0')
  return (if x < 0 then "-" else "") ++ fmt (scaled / 10000) ++ "," ++ String.ofList fraction.reverse

/-- Priblizna sirka znaku v terminalu podle bloku Unicode: kombinujici diakritika, spojovace
a volice variant 0, vychodoasijske siroke znaky a piktogramy emoji 2, ostatni 1. Uplna tabulka
sirek by byla radove delsi a terminaly se v ni u emoji stejne neshoduji. -/
def charWidth (c : Char) : Nat :=
  let n := c.toNat
  let within (lo hi : Nat) := lo ≤ n && n ≤ hi
  if within 0x0300 0x036F || within 0x200B 0x200F || within 0xFE00 0xFE0F then 0
  else if within 0x1100 0x115F || within 0x2E80 0xA4CF || within 0xAC00 0xD7A3 || within 0xF900 0xFAFF
      || within 0xFE30 0xFE6F || within 0xFF00 0xFF60 || within 0xFFE0 0xFFE6 || within 0x1F300 0x1FAFF
      || within 0x20000 0x3FFFD then 2
  else 1

def displayWidth (s : String) : Nat := s.toList.foldl (· + charWidth ·) 0

def padL (n : Nat) (s : String) : String := String.ofList (List.replicate (n - displayWidth s) ' ') ++ s
def padR (n : Nat) (s : String) : String := s ++ String.ofList (List.replicate (n - displayWidth s) ' ')

end CzTax
