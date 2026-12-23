// java-kind: library

package com.example;

public class CommentBeforeSuper extends Base {
    CommentBeforeSuper(int size) {
        // The size is checked by the base class.
        super(size);
    }
}
