// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class ParameterAssignmentShadow {
    private final List<String> items;

    public ParameterAssignmentShadow(List<String> items) {
        items = new ArrayList<>();
        this.items = List.copyOf(items);
    }

    public List<String> items() {
        return items;
    }
}
