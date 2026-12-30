// java-kind: library

package com.example;

import java.util.List;

public class HolderFieldReturn {
    private final List<String> items;
    private final Holder holder;

    public HolderFieldReturn(List<String> items, Holder holder) {
        this.items = items;
        this.holder = holder;
    }

    public List<String> items() {
        return this.holder.items;
    }

    public static class Holder {
        private final List<String> items = List.of();
    }
}
