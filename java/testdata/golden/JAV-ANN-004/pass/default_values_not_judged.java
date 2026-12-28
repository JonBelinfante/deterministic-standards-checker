// java-kind: library

package com.example;

/** Holder. */
public @interface DefaultValuesNotJudged {
    /** Roles. */
    String[] roles() default "admin";

    /** None. */
    String[] none() default {};

    /** Two. */
    String[] two() default {"admin", "staff"};
}
