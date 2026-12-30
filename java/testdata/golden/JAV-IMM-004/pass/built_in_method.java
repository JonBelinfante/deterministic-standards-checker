// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class BuiltInMethod {
    private static final List<String> NAMES = build();

    private static List<String> build() {
        final List<String> names = new ArrayList<>();
        names.add("a");
        return List.copyOf(names);
    }
}
