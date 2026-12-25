export interface InsuredParcelInput {
  number: string;
  weightKg: number;
  valueEur: number;
  rate?: number;
  deductibleEur?: number;
}

/** A parcel insured for its declared value. */
export class InsuredParcel {
  readonly number: string;
  readonly weightKg: number;
  readonly valueEur: number;
  readonly rate: number;
  readonly deductibleEur: number;

  constructor(input: InsuredParcelInput) {
    if (!/^[A-Z]{2}\d{6}$/.test(input.number)) {
      throw new RangeError(`not a parcel number: ${input.number}`);
    }
    if (!(input.weightKg > 0)) throw new RangeError("weight must be positive");
    if (!(input.valueEur >= 0)) throw new RangeError("value cannot be negative");
    this.number = input.number;
    this.weightKg = input.weightKg;
    this.valueEur = input.valueEur;
    this.rate = input.rate ?? 0.02;
    this.deductibleEur = input.deductibleEur ?? 25;
    Object.freeze(this);
  }

  /** What the sender pays for the insurance. */
  premium(): number {
    return Math.max(1.5, this.valueEur * this.rate);
  }

  /** What the insurance pays for a damage, never more than the value. */
  payout(damageEur: number): number {
    if (damageEur < 0) throw new RangeError("damage cannot be negative");
    return Math.min(this.valueEur, Math.max(0, damageEur - this.deductibleEur));
  }

  label(): string {
    return `${this.number} (${this.weightKg.toFixed(1)} kg)`;
  }
}
