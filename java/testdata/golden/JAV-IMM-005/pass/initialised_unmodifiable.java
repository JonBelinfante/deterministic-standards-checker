// java-kind: library

package com.example;

import java.util.Arrays;
import java.util.Collections;
import java.util.List;

public class InitialisedUnmodifiable {
    private final List<String> names = Collections.unmodifiableList(Arrays.asList("a"));

    public List<String> names() {
        return names;
    }
}
