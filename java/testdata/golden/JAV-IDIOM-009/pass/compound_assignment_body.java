// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class CompoundAssignmentBody {
    String joined(List<String> items, String total) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            total += item;
        }
        return total + names.size();
    }
}
