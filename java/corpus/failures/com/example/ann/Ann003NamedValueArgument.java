// java-kind: library
// An annotation type whose retention is written with value =.

package com.example.ann;

import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;

/**
 * Names the team that looks after a type.
 */
@Retention(value = RetentionPolicy.RUNTIME)
public @interface Ann003NamedValueArgument {

  /**
   * Gives the name of the team.
   *
   * @return the name
   */
  String team();
}
