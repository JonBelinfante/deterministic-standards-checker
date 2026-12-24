// java-kind: library

package com.example;

import java.util.function.Supplier;

public class QualifiedAnnotationsExempt implements Supplier<String> {
    @java.lang.Override
    public String get() {
        return null;
    }

    @javax.annotation.Nullable
    public String find() {
        return null;
    }
}
