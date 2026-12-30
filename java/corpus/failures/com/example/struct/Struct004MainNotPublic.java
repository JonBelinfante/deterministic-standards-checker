// java-kind: application
// An application whose main method is not public, so it is not the entry point.

package com.example.struct;

/**
 * Prints a greeting.
 */
public final class Struct004MainNotPublic {

  static void main(String[] args) {
    String name = args.length > 0 ? args[0] : "world";
    System.out.println(buildGreeting(name));
  }

  private static String buildGreeting(String name) {
    return "Hello, " + name + "!";
  }
}
