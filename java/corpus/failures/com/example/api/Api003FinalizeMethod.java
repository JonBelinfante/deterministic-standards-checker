// java-kind: library
// A library with a finalize method that marks the object as released.

package com.example.api;

/**
 * A handle on a resource that is released when the handle is collected.
 */
public final class Api003FinalizeMethod {

  private boolean released;

  /**
   * Releases the resource, when the handle is collected.
   */
  protected void finalize() {
    released = true;
  }

  /**
   * Tests whether the resource has been released.
   *
   * @return true if it has been released
   */
  public boolean isReleased() {
    return released;
  }
}
