// java-kind: library

package com.example;

/** Holder. */
public @interface DefaultBracesSingle {
    /** Roles. */
    String[] roles() default {"admin"};
}
