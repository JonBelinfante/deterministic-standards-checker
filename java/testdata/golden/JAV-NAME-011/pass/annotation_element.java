// java-kind: library

package com.example;

public @interface AnnotationElement {
    String[] value();

    int retries() default 1;
}
