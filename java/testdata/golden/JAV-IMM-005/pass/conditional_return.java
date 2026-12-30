// java-kind: library

package com.example;

import java.util.List;

public class ConditionalReturn {
    private final List<String> names;

    public ConditionalReturn(List<String> names) {
        this.names = names;
    }

    public List<String> pick(boolean flag, List<String> other) {
        return flag ? names : other;
    }
}
