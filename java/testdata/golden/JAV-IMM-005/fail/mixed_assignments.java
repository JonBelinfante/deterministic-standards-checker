// java-kind: library

package com.example;

import java.util.List;

public class MixedAssignments {
    private final List<String> names;

    public MixedAssignments() {
        this.names = List.of();
    }

    public MixedAssignments(List<String> names) {
        this.names = names;
    }

    public List<String> names() {
        return names;
    }
}
