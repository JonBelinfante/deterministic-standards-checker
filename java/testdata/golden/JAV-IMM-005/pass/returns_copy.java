// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class ReturnsCopy {
    private final List<String> names;

    public ReturnsCopy(List<String> names) {
        this.names = names;
    }

    public List<String> copy() {
        return List.copyOf(names);
    }

    public List<String> fresh() {
        return new ArrayList<>(names);
    }

    public List<String> view() {
        return Collections.unmodifiableList(names);
    }

    public List<String> sorted() {
        return names.stream().sorted().toList();
    }
}
