// java-kind: library
// A library in the unnamed package: it has no package declaration.

import java.util.Locale;

/**
 * Turns names into the form used in file names.
 */
public final class Struct006NoPackage {

  /**
   * Turns a name into lower case with dashes in place of spaces.
   *
   * @param name the name to turn
   * @return the name as used in a file name
   */
  public static String toFileName(String name) {
    return name.trim().toLowerCase(Locale.ROOT).replace(' ', '-');
  }
}
