// java-kind: library

package com.example;

import java.util.List;

public class StreamUsed {
    List<String> trimmed(List<String> items) {
        return items.stream().map(String::trim).toList();
    }
}
