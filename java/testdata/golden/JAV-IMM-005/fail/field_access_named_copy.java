// java-kind: library

package com.example;

import java.util.List;

public class FieldAccessNamedCopy {
    private List<String> items = Defaults.copyList;

    public List<String> items() {
        return items;
    }

    private static class Defaults {
        private static final List<String> copyList = List.of();
    }
}
