import { StaticPage } from "./StaticPage";

export function Terms() {
  return (
    <StaticPage title="Terms & conditions">
      <p>
        By placing an order on GiftAura, you confirm the delivery details you provide are accurate. We are not
        responsible for delays caused by an incorrect address or an unreachable recipient.
      </p>
      <p>
        Prices are listed in Indian Rupees (₹) and include applicable taxes. Coupons cannot be combined unless
        explicitly stated, and are subject to the minimum order value and validity window shown at checkout.
      </p>
      <p>
        We reserve the right to cancel orders in cases of suspected fraud, pricing errors, or inventory
        unavailability — in which case any payment collected will be fully refunded.
      </p>
    </StaticPage>
  );
}
