// java-kind: library

package com.example;

public class UnderscoreInNames {
    // An underscore in a comment is not a name.
    String text = "_";

    int run() {
        int _count = 1;
        int count_ = 2;
        int first_count = 3;
        int __ = 4;
        return _count + count_ + first_count + __;
    }
}
