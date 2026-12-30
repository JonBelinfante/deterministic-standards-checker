// java-kind: library
// A library with a switch statement that uses colon labels.

package com.example.idiom;

/**
 * Writes labels for levels.
 */
public final class Idiom001ColonSwitch {

  /**
   * Appends the label of a level to a builder.
   *
   * @param builder the builder that receives the label
   * @param level the level: 0 is low, 1 is medium, anything else is high
   */
  public static void appendLabel(StringBuilder builder, int level) {
    switch (level) {
      case 0:
        builder.append("low");
        break;
      case 1:
        builder.append("medium");
        break;
      default:
        builder.append("high");
        break;
    }
  }
}
