// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class ThisAddCall {
    List<String> copied(List<String> items) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            this.add(item);
        }
        return names;
    }
}
