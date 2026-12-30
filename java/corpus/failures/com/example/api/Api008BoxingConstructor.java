// java-kind: library
// A library that boxes an int with new Integer.

package com.example.api;

import java.util.HashMap;
import java.util.Map;

/**
 * Keeps the daily limits of accounts.
 */
public final class Api008BoxingConstructor {

  private final Map<String, Integer> limits = new HashMap<>();

  /**
   * Sets the limit of an account.
   *
   * @param account the name of the account
   * @param limit the limit
   */
  public void setLimit(String account, int limit) {
    limits.put(account, new Integer(limit));
  }

  /**
   * Finds the limit of an account.
   *
   * @param account the name of the account
   * @return the limit, or 0 if none is set
   */
  public int findLimit(String account) {
    return limits.getOrDefault(account, 0);
  }
}
