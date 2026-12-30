// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Supplier;

public class OverrideWithOtherAnnotation implements Supplier<List<String>> {
    @Deprecated
    @Override
    public List<String> get() {
        return null;
    }
}
