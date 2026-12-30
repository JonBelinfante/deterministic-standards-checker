// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class IncrementBody {
    int counted(List<String> items, int count) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            count++;
        }
        return names.size() + count;
    }
}
