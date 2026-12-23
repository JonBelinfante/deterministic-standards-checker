// java-kind: library
// A library that chooses a default with a conditional expression that tests for null.

package com.example.opt;

/**
 * Describes the owner of an account.
 */
public final class Opt003NullTernary {

  private Opt003NullTernary() {
  }

  /**
   * Describes an owner, with a word for an account that has none.
   *
   * @param owner the name of the owner, or null if the account has none
   * @return the name of the owner, or "nobody"
   */
  public static String describeOwner(String owner) {
    return owner != null ? owner : "nobody";
  }
}
