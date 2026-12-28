// java-kind: library
// An annotation type whose target is an array of one element, in braces.

package com.example.ann;

import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

/**
 * Marks a method whose calls are written to the audit log.
 */
@Retention(RetentionPolicy.RUNTIME)
@Target({ElementType.METHOD})
public @interface Ann004OneElementArray {

  /**
   * Gives the name of the action in the log.
   *
   * @return the name of the action
   */
  String action();
}
