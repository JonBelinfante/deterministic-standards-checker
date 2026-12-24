// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class DeepCopyName {
    private final List<String> names;

    public DeepCopyName(List<String> names) {
        this.names = deepCopy(names);
    }

    public List<String> names() {
        return names;
    }

    private static List<String> deepCopy(List<String> source) {
        return new ArrayList<>(source);
    }
}
