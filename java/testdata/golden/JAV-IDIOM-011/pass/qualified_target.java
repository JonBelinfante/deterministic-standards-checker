// java-kind: library

package com.example;

public class QualifiedTarget {
    private String text = "";

    void repeat(QualifiedTarget holder, String part, int times) {
        for (int round = 0; round < times; round++) {
            holder.text += part;
        }
    }
}
