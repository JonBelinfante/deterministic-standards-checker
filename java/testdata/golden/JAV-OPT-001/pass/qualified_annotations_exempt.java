// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Supplier;

public class QualifiedAnnotationsExempt implements Supplier<List<String>> {
    @java.lang.Override
    public List<String> get() {
        return null;
    }

    @javax.annotation.Nullable
    public List<String> find() {
        return null;
    }
}
