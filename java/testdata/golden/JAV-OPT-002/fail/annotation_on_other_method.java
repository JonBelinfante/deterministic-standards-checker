// java-kind: library

package com.example;

import java.util.function.Supplier;

public class AnnotationOnOtherMethod implements Supplier<String> {
    @Override
    public String get() {
        return null;
    }

    public String find() {
        return null;
    }
}
