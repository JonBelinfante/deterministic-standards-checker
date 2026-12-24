// java-kind: library

package com.example;

import java.util.Arrays;
import java.util.List;

public class InitialisedCopyOf {
    private final List<String> names = List.copyOf(Arrays.asList("a", "b"));

    public List<String> names() {
        return names;
    }
}
