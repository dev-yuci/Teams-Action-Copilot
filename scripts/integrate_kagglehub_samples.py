"""
Integrate KaggleHub extracted samples into main training dataset
"""
import pandas as pd
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABEL_CSV = HERE.parent / 'backend' / 'examples' / 'label.csv'
KAGGLEHUB_SAMPLES = HERE / 'kagglehub_extracted_samples.csv'

def integrate_kagglehub_samples():
    """
    Integrate validated KaggleHub samples into main dataset
    """
    print("🔗 KAGGLEHUB SAMPLES INTEGRATION")
    print("=" * 50)
    
    # Load existing dataset
    try:
        existing_df = pd.read_csv(LABEL_CSV)
        print(f"📊 Current dataset: {len(existing_df)} samples")
        print(f"📋 Current distribution:")
        current_dist = existing_df['label'].value_counts()
        for label, count in current_dist.items():
            print(f"   {label}: {count}")
    except Exception as e:
        print(f"❌ Error loading existing dataset: {e}")
        return
    
    # Load KaggleHub samples
    try:
        kaggle_df = pd.read_csv(KAGGLEHUB_SAMPLES)
        print(f"\n📥 KaggleHub samples: {len(kaggle_df)} samples")
        print(f"📋 KaggleHub distribution:")
        kaggle_dist = kaggle_df['label'].value_counts()
        for label, count in kaggle_dist.items():
            print(f"   {label}: {count}")
    except Exception as e:
        print(f"❌ Error loading KaggleHub samples: {e}")
        print(f"💡 Please ensure kagglehub_processor.py completed successfully")
        return
    
    # Show confidence distribution
    if 'confidence' in kaggle_df.columns:
        print(f"\n🎯 Confidence distribution:")
        conf_dist = kaggle_df['confidence'].value_counts()
        for conf, count in conf_dist.items():
            print(f"   {conf}: {count}")
    
    # Quality filtering
    print(f"\n🔍 Applying quality filters...")
    
    # Filter by confidence (only high and medium)
    high_quality = kaggle_df[kaggle_df['confidence'].isin(['high', 'medium'])]
    print(f"✅ High/Medium confidence: {len(high_quality)} samples")
    
    # Filter by length (reasonable range for our model)
    length_filtered = high_quality[
        (high_quality['text'].str.len() >= 30) & 
        (high_quality['text'].str.len() <= 200)
    ]
    print(f"✅ Length filtered (30-200 chars): {len(length_filtered)} samples")
    
    # Remove potential duplicates with existing data
    existing_texts = set(existing_df['text'].str.lower().str.strip())
    new_samples = length_filtered[
        ~length_filtered['text'].str.lower().str.strip().isin(existing_texts)
    ]
    print(f"✅ Unique samples: {len(new_samples)} samples")
    
    if len(new_samples) == 0:
        print("⚠️ No new unique samples to integrate")
        return
    
    # Prepare for integration
    integration_df = new_samples[['text', 'label']].copy()
    integration_df['source'] = 'kagglehub'
    integration_df['confidence_level'] = new_samples['confidence']
    
    # Balance the dataset - don't overwhelm with English samples
    action_samples = integration_df[integration_df['label'] == 'ACTION']
    decision_samples = integration_df[integration_df['label'] == 'DECISION']
    
    # MAXIMUM limits - go for 10K+ dataset!
    max_actions = min(len(action_samples), 6000)  # Max 6000 actions  
    max_decisions = min(len(decision_samples), 2000)  # Max 2000 decisions
    
    # Select best samples (high confidence first)
    final_actions = action_samples.head(max_actions)
    final_decisions = decision_samples.head(max_decisions)
    
    final_integration = pd.concat([final_actions, final_decisions]).reset_index(drop=True)
    
    print(f"\n📊 Final integration plan:")
    print(f"  Actions: {len(final_actions)}")
    print(f"  Decisions: {len(final_decisions)}")
    print(f"  Total new samples: {len(final_integration)}")
    
    # Show sample data
    print(f"\n📝 Sample ACTION examples:")
    for i, (_, row) in enumerate(final_actions.head(3).iterrows()):
        print(f"{i+1}. [{row['confidence_level']}] {row['text'][:80]}...")
    
    print(f"\n📝 Sample DECISION examples:")
    for i, (_, row) in enumerate(final_decisions.head(3).iterrows()):
        print(f"{i+1}. [{row['confidence_level']}] {row['text'][:80]}...")
    
    # Combine with existing data
    combined_df = pd.concat([existing_df, final_integration]).reset_index(drop=True)
    
    # Remove any duplicates that might have slipped through
    original_size = len(combined_df)
    combined_df = combined_df.drop_duplicates(subset=['text']).reset_index(drop=True)
    duplicates_removed = original_size - len(combined_df)
    
    if duplicates_removed > 0:
        print(f"🧹 Removed {duplicates_removed} duplicate(s)")
    
    # Save enhanced dataset
    combined_df.to_csv(LABEL_CSV, index=False)
    
    print(f"\n✅ INTEGRATION COMPLETE!")
    print(f"📈 Dataset size: {len(existing_df)} → {len(combined_df)} (+{len(combined_df) - len(existing_df)})")
    print(f"📊 New distribution:")
    new_dist = combined_df['label'].value_counts()
    for label, count in new_dist.items():
        print(f"   {label}: {count}")
    
    # Calculate improvement metrics
    print(f"\n📊 IMPROVEMENT METRICS:")
    action_increase = len(combined_df[combined_df['label'] == 'ACTION']) - len(existing_df[existing_df['label'] == 'ACTION'])
    decision_increase = len(combined_df[combined_df['label'] == 'DECISION']) - len(existing_df[existing_df['label'] == 'DECISION'])
    
    print(f"📈 ACTION samples: +{action_increase}")
    print(f"📈 DECISION samples: +{decision_increase}")
    
    if 'source' in combined_df.columns:
        kaggle_samples = len(combined_df[combined_df['source'] == 'kagglehub'])
        print(f"🌐 Real-world samples added: {kaggle_samples}")
    
    print(f"\n🚀 NEXT STEP: Retrain model with enhanced dataset")
    print(f"   Run: cd backend && python ml/train.py")

def show_integration_preview():
    """
    Show preview of what will be integrated without actually doing it
    """
    print("👀 KAGGLEHUB INTEGRATION PREVIEW")
    print("=" * 40)
    
    try:
        existing_df = pd.read_csv(LABEL_CSV)
        kaggle_df = pd.read_csv(KAGGLEHUB_SAMPLES)
        
        print(f"📊 Current dataset: {len(existing_df)} samples")
        print(f"📥 Available KaggleHub samples: {len(kaggle_df)} samples")
        
        # Preview quality filtering
        high_quality = kaggle_df[kaggle_df['confidence'].isin(['high', 'medium'])]
        print(f"✅ High/Medium confidence: {len(high_quality)}")
        
        length_filtered = high_quality[
            (high_quality['text'].str.len() >= 30) & 
            (high_quality['text'].str.len() <= 200)
        ]
        print(f"✅ Length filtered: {len(length_filtered)}")
        
        print(f"\n📊 Confidence distribution:")
        print(kaggle_df['confidence'].value_counts())
        
        print(f"\n📋 Label distribution:")
        print(kaggle_df['label'].value_counts())
        
        print(f"\n📝 Top 5 high-confidence samples:")
        top_samples = kaggle_df[kaggle_df['confidence'] == 'high'].head(5)
        for i, (_, row) in enumerate(top_samples.iterrows()):
            print(f"{i+1}. [{row['label']}] {row['text'][:80]}...")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Please ensure kagglehub_processor.py completed successfully")

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        show_integration_preview()
    else:
        integrate_kagglehub_samples()
