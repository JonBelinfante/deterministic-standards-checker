// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class TwoDeclarators {
    List<String> copied(List<String> items) {
        List<String> first = new ArrayList<>(), second = new ArrayList<>();
        for (String item : items) {
            first.add(item);
        }
        return second;
    }
}
