// java-kind: library

package com.example;

import java.util.List;

public record RecordAccessor(List<String> names) {
    public List<String> names() {
        return names;
    }
}
