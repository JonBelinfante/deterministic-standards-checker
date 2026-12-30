// java-kind: library
// A library that repeats the type arguments in a new expression.

package com.example.type;

import java.util.ArrayList;
import java.util.List;

/**
 * Lists the names of a pair.
 */
public final class Type003RepeatedTypeArguments {

  /**
   * Lists two names in the order given.
   *
   * @param first the first name
   * @param second the second name
   * @return the two names
   */
  public static List<String> listNames(String first, String second) {
    List<String> names = new ArrayList<String>();
    names.add(first);
    names.add(second);
    return names;
  }
}
