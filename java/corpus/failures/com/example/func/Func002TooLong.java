// java-kind: library
// A library with a method of 42 lines that only builds a text.

package com.example.func;

/**
 * Builds the text of a receipt.
 */
public final class Func002TooLong {

  /**
   * Builds a receipt with the terms of sale at the end.
   *
   * @param shop the name of the shop
   * @param customer the name of the customer
   * @param item the item that was sold
   * @param cents the price in cents
   * @return the text of the receipt
   */
  public static String formatReceipt(String shop, String customer, String item, int cents) {
    StringBuilder receipt = new StringBuilder();
    receipt.append("RECEIPT\n");
    receipt.append("=======\n");
    receipt.append("Shop: ").append(shop).append('\n');
    receipt.append("Customer: ").append(customer).append('\n');
    receipt.append('\n');
    receipt.append("Item: ").append(item).append('\n');
    receipt.append("Price in cents: ").append(cents).append('\n');
    receipt.append('\n');
    receipt.append("Terms of sale\n");
    receipt.append("-------------\n");
    receipt.append("1. Goods are sold as seen.\n");
    receipt.append("2. Keep this receipt as proof of purchase.\n");
    receipt.append("3. Goods may be returned within a month.\n");
    receipt.append("4. Returned goods must be unused.\n");
    receipt.append("5. Returned goods must be in their box.\n");
    receipt.append("6. Refunds go back to the way of payment.\n");
    receipt.append("7. Sale items cannot be returned.\n");
    receipt.append("8. Gift items may be swapped for credit.\n");
    receipt.append("9. Credit does not expire.\n");
    receipt.append("10. Credit cannot be paid out in cash.\n");
    receipt.append("11. Repairs are made free within a year.\n");
    receipt.append("12. Repairs need the receipt.\n");
    receipt.append("13. Damage by the customer is not repaired free.\n");
    receipt.append("14. Delivery is paid by the customer.\n");
    receipt.append("15. Late delivery gives no right to a refund.\n");
    receipt.append("16. Complaints go to the manager.\n");
    receipt.append("17. Complaints must be made in writing.\n");
    receipt.append("18. The shop keeps a record of each complaint.\n");
    receipt.append("19. The shop answers within a week.\n");
    receipt.append("20. These terms may change without notice.\n");
    receipt.append("21. The newest terms are on the wall.\n");
    receipt.append("22. Questions are welcome at the desk.\n");
    receipt.append("23. Lost receipts cannot be replaced.\n");
    receipt.append("24. Prices include sales tax.\n");
    receipt.append("25. Cards are charged when the goods leave the shop.\n");
    receipt.append("26. The shop is closed on public holidays.\n");
    receipt.append('\n');
    receipt.append("Thank you for your custom.\n");
    return receipt.toString();
  }
}
