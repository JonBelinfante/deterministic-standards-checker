// java-kind: library

package com.example;

import java.util.function.Supplier;

public class OverrideExempt implements Supplier<String> {
    @Override
    public String get() {
        return null;
    }
}
