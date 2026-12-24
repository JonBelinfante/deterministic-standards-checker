// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Supplier;

public class OverrideExempt implements Supplier<List<String>> {
    @Override
    public List<String> get() {
        return null;
    }
}
