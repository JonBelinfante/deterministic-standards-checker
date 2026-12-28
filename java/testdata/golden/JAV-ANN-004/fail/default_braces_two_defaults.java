// java-kind: library

package com.example;

/** Holder. */
public @interface DefaultBracesTwoDefaults {
    /** Roles. */
    String[] roles() default {"admin"};

    /** None. */
    String[] none() default {};

    /** Groups. */
    Class<?>[] groups() default {Object.class};
}
