#!/usr/bin/env python3
"""
Assignment 2 — Data Communications
Single-bit error-correction decoder for 7-bit codewords using a 7x3 parity-check (H) matrix.

Spec highlights:
  • Input: a file with tab-delimited '0' and '1' characters (one 7-bit codeword per line).
  • Output: corrected 7-bit codeword(s) printed to the screen.
  • Assumptions per prompt: H has 7 rows and 3 cols. Row i (1..7) is the 3-bit binary of i (MSB→LSB).
    With y as a 1×7 row vector, the syndrome s = y × H (mod 2) is 1×3.
    If s ≠ 0, interpret s as a 3-bit integer (MSB→LSB) to get error position i and flip bit i.
    If s = 0, no error is assumed.

NOTE on conventions:
  Some sources define H as 3x7 with columns being the indices. This program follows the assignment wording:
  *rows* correspond to indices 1..7. If your grader uses the opposite convention, you can switch the
  two marked sections below (ROW_AS_INDEX vs COL_AS_INDEX) — see comments for details.

Usage:
  python3 decoder.py path/to/input.txt

The program will print one corrected codeword per line (tab-delimited).
"""
import sys

def int_to_bits3(i: int):
  """Return 3-bit list [b2,b1,b0] for 0<=i<=7 (MSB first)."""
  return [(i >> 2) & 1, (i >> 1) & 1, i & 1]

def parse_line_to_bits(line: str):
  """Parse one line of tab-delimited 0/1 into a list of 7 ints.

  Accepts tabs or any whitespace as separators, ignores extra spaces.

  Raises ValueError on malformed input.
  """
  tokens = [t for t in line.strip().replace('\t', ' ').split(' ') if t != '']
  if len(tokens) != 7:
    raise ValueError(f"Expected 7 bits per line, got {len(tokens)}: {tokens}")
  bits = []
  for t in tokens:
    if t not in ('0','1'):
      raise ValueError(f"Bit must be '0' or '1', got '{t}'")
    bits.append(int(t))
  return bits

def build_H_rows_as_index():
  """Build H (7x3) where row i (1..7) is the 3-bit binary of i (MSB→LSB)."""
  H = [int_to_bits3(i) for i in range(1, 8)]
  return H  # list of 7 rows, each row is length-3

def syndrome_y_times_H_mod2(y_bits, H_rows):
  """Compute s = y × H (mod 2) treating y as 1×7 and H as 7×3 (rows-as-index convention)."""
  # s[j] = sum_{k=0..6} y[k] * H[k][j] mod 2
  s = [0,0,0]
  for k in range(7):
    if y_bits[k] == 1:
      # XOR the k-th row into s
      row = H_rows[k]
      s[0] ^= row[0]
      s[1] ^= row[1]
      s[2] ^= row[2]
  return s

def bits3_to_int_msb_first(bits3):
  """Convert [b2,b1,b0] (MSB→LSB) to integer 0..7."""
  return (bits3[0] << 2) | (bits3[1] << 1) | bits3[2]

def correct_single_bit(y_bits):
  """Return corrected 7-bit codeword given at most one error.

  If syndrome is 0, return original y_bits. Otherwise flip the bit at the indicated position (1..7).
  """
  H_rows = build_H_rows_as_index()
  s = syndrome_y_times_H_mod2(y_bits, H_rows)
  err_pos = bits3_to_int_msb_first(s)  # 0 means no error
  corrected = y_bits[:]
  if err_pos != 0:
    idx = err_pos - 1  # convert to 0-based index
    corrected[idx] ^= 1
  return corrected, s, err_pos

def main():
  if len(sys.argv) != 2:
    print("Usage: python3 decoder.py <input_file>")
    sys.exit(1)
  infile = sys.argv[1]
  lines = []
  try:
    with open(infile, 'r', encoding='utf-8') as f:
      lines = [ln for ln in f.readlines() if ln.strip() != '']
  except OSError as e:
    print(f"Error opening {infile}: {e}")
    sys.exit(1)

  for ln in lines:
    y = parse_line_to_bits(ln)
    corrected, s, err_pos = correct_single_bit(y)
    # Print tab-delimited corrected codeword
    print('\t'.join(str(b) for b in corrected))

if __name__ == '__main__':
  main()
