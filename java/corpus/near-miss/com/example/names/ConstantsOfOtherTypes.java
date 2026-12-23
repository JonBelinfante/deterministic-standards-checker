// java-kind: library
// A library with constants of types that the naming rule does not list, written in camel case.

package com.example.names;

import java.util.List;
import java.util.Map;
import java.util.logging.Logger;

/**
 * Looks up default settings and logs what it finds.
 */
public final class ConstantsOfOtherTypes {

  private static final Logger log = Logger.getLogger(ConstantsOfOtherTypes.class.getName());
  private static final List<String> defaultNames = List.of("alpha", "beta", "gamma");
  private static final Map<String, Integer> defaultLimits = Map.of("alpha", 10, "beta", 20);
  private static final int MAX_NAMES = 3;

  /**
   * Gives the default names.
   *
   * @return the names, which cannot be changed
   */
  public static List<String> getDefaultNames() {
    return defaultNames;
  }

  /**
   * Gives the limit of a name, and logs a warning when there is none.
   *
   * @param name the name to look up
   * @return the limit, or 0 if the name has none
   */
  public static int getLimit(String name) {
    Integer limit = defaultLimits.get(name);
    if (limit == null) {
      log.warning("no limit for " + name);
      return 0;
    }
    return limit;
  }

  /**
   * Tells whether a list holds as many names as are allowed.
   *
   * @param names the names so far
   * @return true if the list is full
   */
  public static boolean isFull(List<String> names) {
    return names.size() >= MAX_NAMES;
  }
}
