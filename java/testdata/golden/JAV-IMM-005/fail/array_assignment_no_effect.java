// java-kind: library

package com.example;

import java.util.List;

public class ArrayAssignmentNoEffect {
    private List<String> items;

    public ArrayAssignmentNoEffect(List<String> items, String[] arr) {
        this.items = items;
        arr[0] = "a";
    }

    public List<String> items() {
        return items;
    }
}
