// java-kind: library
// A library with names and text that look like newer Java syntax, and are plain Java 21.

package com.example.forms;

import java.lang.module.ModuleDescriptor;

/**
 * Holds a module number and a label.
 */
public final class NewerLookalikes {

  private static final String PAIR_NAME = "a_b";

  private final int module;
  private final String label;

  /** The pass of a build. */
  public enum Mode {
    FIRST_PASS,
    SECOND_PASS
  }

  /**
   * Creates a holder with the standard label.
   *
   * @param module the module number, raised to 1 if it is lower
   */
  public NewerLookalikes(int module) {
    this(Math.max(module, 1), PAIR_NAME);
  }

  private NewerLookalikes(int module, String label) {
    this.module = module;
    this.label = label;
  }

  /**
   * Gives the module number.
   *
   * @return the number, at least 1
   */
  public int getModule() {
    return module;
  }

  /**
   * Gives the label.
   *
   * @return the label
   */
  public String getLabel() {
    return label;
  }

  /**
   * Gives the mode of a pass.
   *
   * @param pass the number of the pass
   * @return the first mode for pass 1, else the second
   */
  public static Mode getMode(int pass) {
    return pass == 1 ? Mode.FIRST_PASS : Mode.SECOND_PASS;
  }

  /**
   * Says a count in words.
   *
   * @param count the count
   * @return one, two or many
   */
  public static String describeCount(int count) {
    // A backslash before a brace, as in \{ here, is plain text in a comment.
    return switch (count) {
      case 1 -> "one";
      case 2 -> "two";
      default -> "many";
    };
  }

  /**
   * Reads a module version.
   *
   * @param text a version such as {@code 1.2.3}
   * @return the version, written out again
   */
  public static String parseVersion(String text) {
    return ModuleDescriptor.Version.parse(text).toString();
  }
}
