// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class ConstructorCopyCall {
    private final List<String> names;

    public ConstructorCopyCall(List<String> names) {
        this.names = copy(names);
    }

    public List<String> names() {
        return names;
    }

    private static List<String> copy(List<String> source) {
        return new ArrayList<>(source);
    }
}
