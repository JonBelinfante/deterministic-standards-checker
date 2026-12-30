// java-kind: library

package com.example;

/** Holder. */
public @interface AnnotationTypeElement {
    /** Values. */
    String value();

    /** Ids. */
    int id() default 0;
}
