// java-kind: library

package com.example;

public class WidgetBuilder {
    private int size;

    WidgetBuilder size(int size) {
        this.size = size;
        return this;
    }

    void colour(String colour) {
    }
}
