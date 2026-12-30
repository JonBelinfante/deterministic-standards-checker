// java-kind: library

package com.example;

public class UsesNotJudged {
    <Item extends Comparable<Item>> Item pick(Item first, Item second) {
        return first.compareTo(second) > 0 ? first : second;
    }
}
