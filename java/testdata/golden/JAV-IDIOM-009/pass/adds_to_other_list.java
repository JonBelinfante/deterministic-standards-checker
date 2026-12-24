// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class AddsToOtherList {
    List<String> trimmed(List<String> items, List<String> others) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            others.add(item.trim());
        }
        return names;
    }
}
