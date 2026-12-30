// java-kind: library
// A library that uses numbers in the places where the magic-number rule lets them stand.

package com.example.numbers;

/**
 * Packs and reads small values in an int.
 */
public final class BitAndHexLiterals {

  private static final int FLAGS = 0b1010;

  /** How loud a signal is. */
  public enum Level {
    LOW(10),
    HIGH(250);

    private final int limit;

    Level(int limit) {
      this.limit = limit;
    }

    /**
     * Gives the highest value of the level.
     *
     * @return the limit
     */
    public int getLimit() {
      return limit;
    }
  }

  /**
   * Reads the second byte of a value.
   *
   * @param value the packed value
   * @return the byte, from 0 to 255
   */
  public static int getHighByte(int value) {
    return (value >> 8) & 0xFF;
  }

  /**
   * Turns on the flag bits of a value.
   *
   * @param value the packed value
   * @return the value with the flags set
   */
  public static int setFlags(int value) {
    return value | FLAGS | 0b0100;
  }

  /**
   * Moves a value up by four bits and keeps the low three bits of the result.
   *
   * @param value the value to move
   * @return the moved value, masked
   */
  public static int shiftUp(int value) {
    return (value << 4) & 7;
  }

  /**
   * Names a control code.
   *
   * @param code a character code
   * @return the name of the code
   */
  public static String describeCode(int code) {
    return switch (code) {
      case 10 -> "newline";
      case 13 -> "return";
      case 32 -> "space";
      default -> "other";
    };
  }

  /**
   * Gives the fourth name.
   *
   * @param names at least four names
   * @return the name with index 3
   */
  public static String getFourth(String[] names) {
    return names[3];
  }
}
