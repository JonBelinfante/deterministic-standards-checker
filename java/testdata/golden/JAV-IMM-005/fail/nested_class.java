// java-kind: library

package com.example;

import java.util.List;

public class NestedClass {
    public static class Inner {
        private final List<String> names;

        public Inner(List<String> names) {
            this.names = names;
        }

        public List<String> names() {
            return names;
        }
    }
}
