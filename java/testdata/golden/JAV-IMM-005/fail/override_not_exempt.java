// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Supplier;

public class OverrideNotExempt implements Supplier<List<String>> {
    private final List<String> names;

    public OverrideNotExempt(List<String> names) {
        this.names = names;
    }

    @Override
    public List<String> get() {
        return names;
    }
}
