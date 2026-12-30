// java-kind: library

package com.example;

import java.util.function.Supplier;

public class OverrideWithOtherAnnotation implements Supplier<String> {
    @Deprecated
    @Override
    public String get() {
        return null;
    }
}
