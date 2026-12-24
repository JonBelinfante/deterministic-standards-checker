// java-kind: library

package com.example;

import java.util.List;

public class MakerChain {
    private final List<String> items;

    public MakerChain() {
        this.items = Lists.make().build();
    }

    public List<String> items() {
        return items;
    }

    private static class Lists {
        private static Lists make() {
            return new Lists();
        }

        private List<String> build() {
            return List.of();
        }
    }
}
