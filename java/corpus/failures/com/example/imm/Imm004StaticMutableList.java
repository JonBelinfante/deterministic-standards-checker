// java-kind: library
// A library that keeps registered names in a static final ArrayList.

package com.example.imm;

import java.util.ArrayList;
import java.util.List;

/**
 * Keeps the names that have been registered.
 */
public final class Imm004StaticMutableList {

  private static final List<String> NAMES = new ArrayList<>();

  private Imm004StaticMutableList() {
  }

  /**
   * Registers a name.
   *
   * @param name the name to keep
   */
  public static void registerName(String name) {
    NAMES.add(name);
  }

  /**
   * Lists the names registered so far.
   *
   * @return a copy of the names, in the order they were registered
   */
  public static List<String> listNames() {
    return List.copyOf(NAMES);
  }
}
