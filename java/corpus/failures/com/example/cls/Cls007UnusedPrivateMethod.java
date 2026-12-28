// java-kind: library
// A library with a private method that nothing in the file calls.

package com.example.cls;

/**
 * Formats the names of people.
 */
public final class Cls007UnusedPrivateMethod {

  /**
   * Formats a name with the last name first.
   *
   * @param first the first name
   * @param last the last name
   * @return the last name, a comma and the first name
   */
  public static String formatName(String first, String last) {
    return last + ", " + first;
  }

  private static String formatInitials(String first, String last) {
    return first.charAt(0) + "." + last.charAt(0) + ".";
  }
}
