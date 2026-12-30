// java-kind: library

package com.example;

import java.util.List;

public class OtherAssignmentNoEffect {
    private List<String> items;

    public OtherAssignmentNoEffect(List<String> items, OtherAssignmentNoEffect other) {
        this.items = items;
        other.items = List.of();
    }

    public List<String> items() {
        return items;
    }
}
